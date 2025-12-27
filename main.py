"""
Spotify Genre Organizer Bot
Organiza playlists de Spotify por género automáticamente
"""

import os
import json
import time
from typing import Dict, List, Set
from collections import defaultdict

import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv
from tqdm import tqdm


class SpotifyGenreBot:
    def __init__(self):
        """Inicializa el bot con autenticación de Spotify"""
        load_dotenv()
        
        # Configurar autenticación
        self.scope = "playlist-read-private playlist-read-collaborative playlist-modify-public playlist-modify-private user-library-read"
        
        auth_manager = SpotifyOAuth(
            client_id=os.getenv('SPOTIPY_CLIENT_ID'),
            client_secret=os.getenv('SPOTIPY_CLIENT_SECRET'),
            redirect_uri=os.getenv('SPOTIPY_REDIRECT_URI'),
            scope=self.scope,
            open_browser=True,
            cache_path=".cache"
        )
        
        self.sp = spotipy.Spotify(auth_manager=auth_manager)
        
        # Obtener ID del usuario con manejo de errores
        try:
            self.user_id = self.sp.current_user()['id']
            print(f"✅ Autenticado como: {self.user_id}")
        except Exception as e:
            print(f"⚠️  No se pudo obtener el usuario actual. Usando método alternativo...")
            # Método alternativo: obtener el user_id desde las playlists
            try:
                playlists = self.sp.current_user_playlists(limit=1)
                if playlists and playlists['items']:
                    self.user_id = playlists['items'][0]['owner']['id']
                    print(f"✅ ID de usuario obtenido: {self.user_id}")
                else:
                    raise Exception("No se pudo obtener el ID del usuario")
            except Exception as e2:
                print(f"❌ Error crítico: {e2}")
                print("\n🔍 SOLUCIÓN:")
                print("1. Ve a https://developer.spotify.com/dashboard")
                print("2. Haz clic en tu aplicación")
                print("3. Busca y haz clic en 'Request Extension' o 'Extend Quota'")
                print("4. Completa el formulario (aprobación inmediata)")
                raise
        
        # Cargar mapa de géneros
        self.genre_map = self._load_genre_map()
        
        # Cache para evitar duplicados
        self.created_playlists: Dict[str, str] = {}
        self.processed_tracks: Dict[str, Set[str]] = defaultdict(set)
        
    def _load_genre_map(self) -> Dict[str, str]:
        """Carga el mapa de géneros desde genres_map.json"""
        try:
            with open('genres_map.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  genres_map.json no encontrado, usando mapa básico")
            return self._get_default_genre_map()
    
    def _get_default_genre_map(self) -> Dict[str, str]:
        """Retorna un mapa de géneros predeterminado"""
        return {
            # Rock
            "rock": "Rock",
            "alternative rock": "Rock",
            "indie rock": "Rock",
            "classic rock": "Rock",
            "hard rock": "Rock",
            "punk": "Rock",
            "metal": "Metal",
            "heavy metal": "Metal",
            
            # Pop
            "pop": "Pop",
            "indie pop": "Pop",
            "synth-pop": "Pop",
            "art pop": "Pop",
            
            # Hip-Hop/Rap
            "hip hop": "Hip-Hop",
            "rap": "Hip-Hop",
            "trap": "Hip-Hop",
            "drill": "Hip-Hop",
            
            # Electrónica
            "electronic": "Electrónica",
            "edm": "Electrónica",
            "house": "Electrónica",
            "techno": "Electrónica",
            "dubstep": "Electrónica",
            
            # R&B/Soul
            "r&b": "R&B",
            "soul": "R&B",
            "neo soul": "R&B",
            
            # Latina
            "latin": "Latina",
            "reggaeton": "Latina",
            "salsa": "Latina",
            "bachata": "Latina",
            "regional mexican": "Latina",
            
            # Jazz
            "jazz": "Jazz",
            
            # Clásica
            "classical": "Clásica",
            
            # Country
            "country": "Country",
            
            # Anime/Asiática
            "anime": "Anime/Asiática",
            "j-pop": "Anime/Asiática",
            "j-rock": "Anime/Asiática",
            "japanese": "Anime/Asiática",
            "k-pop": "Anime/Asiática",
            "k-rock": "Anime/Asiática",
            "korean": "Anime/Asiática",
            "c-pop": "Anime/Asiática",
            "mandopop": "Anime/Asiática",
            "cantopop": "Anime/Asiática",
            "vocaloid": "Anime/Asiática",
            "anison": "Anime/Asiática",
            "soundtrack": "Anime/Asiática",
        }
    
    def _map_genre(self, raw_genres: List[str]) -> str:
        """Mapea géneros específicos a géneros generales"""
        if not raw_genres:
            return "Misc"
        
        for genre in raw_genres:
            genre_lower = genre.lower()
            
            # Buscar coincidencia exacta
            if genre_lower in self.genre_map:
                return self.genre_map[genre_lower]
            
            # Buscar coincidencia parcial
            for key, value in self.genre_map.items():
                if key in genre_lower:
                    return value
        
        return "Misc"
    
    def _extract_playlist_id(self, playlist_input: str) -> str:
        """Extrae el ID de la playlist desde URL o ID directo"""
        if 'spotify.com/playlist/' in playlist_input:
            # Extraer ID de URL
            playlist_id = playlist_input.split('playlist/')[-1].split('?')[0]
        else:
            # Asumir que es un ID directo
            playlist_id = playlist_input
        
        return playlist_id
    
    def get_all_playlist_tracks(self, playlist_id: str) -> List[Dict]:
        """Obtiene todas las canciones de una playlist con paginación"""
        tracks = []
        results = self.sp.playlist_tracks(playlist_id)
        
        print(f"📊 Obteniendo canciones de la playlist...")
        
        while results:
            tracks.extend(results['items'])
            if results['next']:
                results = self.sp.next(results)
            else:
                break
        
        print(f"✅ {len(tracks)} canciones encontradas")
        return tracks
    
    def analyze_tracks(self, tracks: List[Dict]) -> Dict[str, List[Dict]]:
        """Analiza las canciones y las agrupa por género"""
        genre_tracks = defaultdict(list)
        
        print("\n🔍 Analizando géneros de las canciones...")
        
        for item in tqdm(tracks, desc="Procesando"):
            if not item['track']:
                continue
            
            track = item['track']
            track_id = track['id']
            
            if not track_id:
                continue
            
            # Obtener artista principal
            if not track['artists']:
                continue
            
            artist_id = track['artists'][0]['id']
            
            # Obtener géneros del artista
            try:
                artist = self.sp.artist(artist_id)
                raw_genres = artist['genres']
            except Exception as e:
                print(f"⚠️  Error obteniendo artista {artist_id}: {e}")
                raw_genres = []
            
            # Mapear a género general
            genre = self._map_genre(raw_genres)
            
            # Agregar a la categoría
            genre_tracks[genre].append({
                'id': track_id,
                'name': track['name'],
                'artist': track['artists'][0]['name']
            })
            
            # Pequeña pausa para evitar rate limiting
            time.sleep(0.05)
        
        return dict(genre_tracks)
    
    def create_or_get_playlist(self, genre: str) -> str:
        """Crea una playlist por género o retorna la existente"""
        playlist_name = f"🎵 {genre}"
        
        # Verificar si ya la creamos en esta ejecución
        if playlist_name in self.created_playlists:
            return self.created_playlists[playlist_name]
        
        # Buscar playlist existente
        playlists = self.sp.current_user_playlists()
        for playlist in playlists['items']:
            if playlist['name'] == playlist_name:
                playlist_id = playlist['id']
                self.created_playlists[playlist_name] = playlist_id
                
                # Cargar tracks existentes para evitar duplicados
                existing = self.sp.playlist_tracks(playlist_id)
                for item in existing['items']:
                    if item['track']:
                        self.processed_tracks[playlist_id].add(item['track']['id'])
                
                return playlist_id
        
        # Crear nueva playlist
        playlist = self.sp.user_playlist_create(
            user=self.user_id,
            name=playlist_name,
            public=False,
            description=f"Generado automáticamente - Género: {genre}"
        )
        
        playlist_id = playlist['id']
        self.created_playlists[playlist_name] = playlist_id
        
        return playlist_id
    
    def add_tracks_to_playlist(self, playlist_id: str, tracks: List[Dict]):
        """Agrega canciones a una playlist evitando duplicados"""
        # Filtrar tracks ya existentes
        new_tracks = [
            t for t in tracks 
            if t['id'] not in self.processed_tracks[playlist_id]
        ]
        
        if not new_tracks:
            return 0
        
        # Spotify permite máximo 100 tracks por request
        track_ids = [t['id'] for t in new_tracks]
        
        for i in range(0, len(track_ids), 100):
            batch = track_ids[i:i+100]
            self.sp.playlist_add_items(playlist_id, batch)
            
            # Marcar como procesados
            for track_id in batch:
                self.processed_tracks[playlist_id].add(track_id)
        
        return len(new_tracks)
    
    def organize_playlist(self, playlist_input: str):
        """Organiza una playlist por género"""
        print("=" * 60)
        print("🎵 SPOTIFY GENRE ORGANIZER BOT")
        print("=" * 60)
        
        # Extraer ID
        playlist_id = self._extract_playlist_id(playlist_input)
        
        # Obtener info de la playlist
        try:
            playlist_info = self.sp.playlist(playlist_id)
            print(f"\n📀 Playlist: {playlist_info['name']}")
            print(f"👤 Por: {playlist_info['owner']['display_name']}")
        except Exception as e:
            print(f"❌ Error: No se pudo acceder a la playlist: {e}")
            return
        
        # Obtener todas las canciones
        tracks = self.get_all_playlist_tracks(playlist_id)
        
        if not tracks:
            print("❌ No se encontraron canciones en la playlist")
            return
        
        # Analizar por género
        genre_tracks = self.analyze_tracks(tracks)
        
        # NUEVO: Filtrar géneros con menos de 4 canciones a Misc
        print("\n🔍 Aplicando filtro de géneros pequeños...")
        min_songs = 4
        filtered_genres = {}
        misc_tracks = []
        
        for genre, track_list in genre_tracks.items():
            if genre == "Misc":
                # Mantener Misc como está
                misc_tracks.extend(track_list)
            elif len(track_list) < min_songs:
                # Mover a Misc si tiene menos de 4 canciones
                print(f"  📦 {genre}: {len(track_list)} canciones → movidas a Misc")
                misc_tracks.extend(track_list)
            else:
                # Mantener el género
                filtered_genres[genre] = track_list
        
        # Agregar todas las canciones misc al final
        if misc_tracks:
            filtered_genres["Misc"] = misc_tracks
        
        # Reemplazar con géneros filtrados
        genre_tracks = filtered_genres
        
        # Crear playlists y agregar canciones
        print("\n🎨 Creando playlists por género...")
        
        total_added = 0
        for genre, tracks in tqdm(genre_tracks.items(), desc="Géneros"):
            playlist_id = self.create_or_get_playlist(genre)
            added = self.add_tracks_to_playlist(playlist_id, tracks)
            total_added += added
            
            if added > 0:
                print(f"  ✅ {genre}: {added} canciones nuevas agregadas ({len(tracks)} total)")
        
        # Resumen final
        print("\n" + "=" * 60)
        print("✨ PROCESO COMPLETADO")
        print("=" * 60)
        print(f"📊 Total de géneros creados: {len(genre_tracks)}")
        print(f"🎵 Canciones nuevas agregadas: {total_added}")
        print(f"🎯 Mínimo de canciones por género: {min_songs}")
        print("\n💡 Revisa tu biblioteca de Spotify para ver las nuevas playlists")


def main():
    """Punto de entrada principal"""
    try:
        bot = SpotifyGenreBot()
        
        print("\n🎯 Ingresa la URL o ID de la playlist de Spotify:")
        playlist_input = input("> ").strip()
        
        if not playlist_input:
            print("❌ Debes proporcionar una URL o ID de playlist")
            return
        
        bot.organize_playlist(playlist_input)
        
    except Exception as e:
        print(f"\n❌ Error fatal: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()