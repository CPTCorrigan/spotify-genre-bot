# 🎵 Spotify Genre Organizer Bot

Bot de Python que organiza automáticamente tus playlists de Spotify por género, creando nuevas playlists clasificadas.

## 📋 Características

- ✅ Autenticación OAuth con Spotify
- ✅ Soporte para playlists grandes (paginación automática)
- ✅ Mapeo inteligente de géneros (específicos → generales)
- ✅ Evita duplicados automáticamente
- ✅ Barra de progreso en consola
- ✅ Playlist "Misc" para canciones sin género claro
- ✅ 100% local (sin bases de datos externas)

## 🚀 Instalación

### 1. Requisitos previos

- Python 3.10 o superior
- Cuenta de Spotify (gratuita o premium)
- Acceso a la [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)

### 2. Clonar o descargar el proyecto

```bash
mkdir spotify_genre_bot
cd spotify_genre_bot
```

Coloca los siguientes archivos en la carpeta:
- `main.py`
- `genres_map.json`
- `requirements.txt`
- `.env`

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar credenciales de Spotify

#### Paso 1: Crear una aplicación en Spotify

1. Ve a [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Inicia sesión con tu cuenta de Spotify
3. Haz clic en "Create app"
4. Completa el formulario:
   - **App name:** Spotify Genre Bot
   - **App description:** Bot para organizar playlists por género
   - **Redirect URI:** `http://127.0.0.1:8888/callback` ⚠️ **MUY IMPORTANTE**
   - Acepta los términos de servicio
5. Haz clic en "Save"

#### Paso 2: Obtener credenciales

1. En la página de tu aplicación, haz clic en "Settings"
2. Copia el **Client ID**
3. Haz clic en "View client secret" y copia el **Client Secret**

#### Paso 3: Configurar el archivo .env

Abre el archivo `.env` y reemplaza con tus credenciales:

```env
SPOTIPY_CLIENT_ID=tu_client_id_aqui
SPOTIPY_CLIENT_SECRET=tu_client_secret_aqui
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
```

## 🎯 Uso

### Ejecución básica

```bash
python main.py
```

El programa te pedirá la URL de una playlist de Spotify:

```
🎯 Ingresa la URL o ID de la playlist de Spotify:
> 
```

### Formatos aceptados

Puedes usar cualquiera de estos formatos:

1. **URL completa:**
   ```
   https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M
   ```

2. **ID de playlist:**
   ```
   37i9dQZF1DXcBWIGoYBM5M
   ```

### Ejemplo completo

```bash
$ python main.py

============================================================
🎵 SPOTIFY GENRE ORGANIZER BOT
============================================================

🎯 Ingresa la URL o ID de la playlist de Spotify:
> https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M

📀 Playlist: Today's Top Hits
👤 Por: Spotify

📊 Obteniendo canciones de la playlist...
✅ 50 canciones encontradas

🔍 Analizando géneros de las canciones...
Procesando: 100%|████████████████| 50/50 [00:15<00:00,  3.21it/s]

🎨 Creando playlists por género...
Géneros: 100%|████████████████| 8/8 [00:03<00:00,  2.15it/s]
  ✅ Pop: 15 canciones nuevas agregadas
  ✅ Hip-Hop: 12 canciones nuevas agregadas
  ✅ Rock: 8 canciones nuevas agregadas
  ✅ Latina: 10 canciones nuevas agregadas
  ✅ Misc: 5 canciones nuevas agregadas

============================================================
✨ PROCESO COMPLETADO
============================================================
📊 Total de géneros: 5
🎵 Canciones nuevas agregadas: 50

💡 Revisa tu biblioteca de Spotify para ver las nuevas playlists
```

## 📁 Estructura del proyecto

```
spotify_genre_bot/
├── main.py              # Código principal del bot
├── genres_map.json      # Mapa de géneros personalizables
├── requirements.txt     # Dependencias de Python
├── .env                 # Credenciales (NO COMPARTIR)
└── README.md           # Este archivo
```

## 🎨 Personalizar géneros

Puedes editar `genres_map.json` para personalizar cómo se clasifican los géneros:

```json
{
  "trap": "Hip-Hop",
  "drill": "Hip-Hop",
  "lo-fi": "Electrónica",
  "vaporwave": "Electrónica"
}
```

**Formato:**
- **Clave:** Género específico que devuelve Spotify (en minúsculas)
- **Valor:** Género general al que quieres mapearlo

## 🔧 Solución de problemas

### Error: "Invalid redirect URI"

**Problema:** La URI de redirección no coincide.

**Solución:**
1. Ve a tu app en [Spotify Dashboard](https://developer.spotify.com/dashboard)
2. Settings → Redirect URIs
3. Asegúrate de que esté **exactamente:** `http://127.0.0.1:8888/callback`
4. Guarda los cambios

### Error: "No token provided"

**Problema:** Credenciales incorrectas o archivo `.env` mal configurado.

**Solución:**
1. Verifica que el archivo `.env` esté en la misma carpeta que `main.py`
2. Verifica que copiaste correctamente el Client ID y Client Secret
3. NO incluyas comillas en el archivo `.env`

### Error: "Playlist not found"

**Problema:** La playlist es privada o el enlace es incorrecto.

**Solución:**
1. Asegúrate de que la playlist sea pública o tuya
2. Copia el enlace directamente desde Spotify (clic derecho → Compartir → Copiar enlace)

### La primera vez te pedirá autorización

Es normal. Se abrirá una ventana del navegador:

1. Inicia sesión en Spotify (si no lo estás)
2. Haz clic en "Agree" para autorizar la aplicación
3. Serás redirigido a una página (puede decir "No se puede acceder")
4. **Copia la URL completa de la barra de direcciones**
5. Pégala en la terminal donde se ejecuta el bot

Esta autorización solo se hace una vez. El token se guarda automáticamente.

## ⚙️ Configuración avanzada

### Limitar rate limiting

Si tienes muchas canciones, puedes ajustar el delay en `main.py`:

```python
time.sleep(0.05)  # Cambiar a 0.1 o 0.2 si hay errores de rate limit
```

### Cambiar visibilidad de playlists

Por defecto, las playlists se crean como **privadas**. Para hacerlas públicas:

En `main.py`, línea ~180:

```python
playlist = self.sp.user_playlist_create(
    user=self.user_id,
    name=playlist_name,
    public=True,  # Cambiar a True
    description=f"Generado automáticamente - Género: {genre}"
)
```

## 📊 Géneros soportados por defecto

El bot incluye mapeo para estos géneros generales:

- 🎸 **Rock** (rock, indie rock, alternative rock, punk rock, etc.)
- 🤘 **Metal** (heavy metal, death metal, metalcore, etc.)
- 🎤 **Pop** (pop, indie pop, synth-pop, K-pop, etc.)
- 🎧 **Hip-Hop** (rap, trap, drill, conscious hip hop, etc.)
- 🎹 **Electrónica** (EDM, house, techno, dubstep, ambient, etc.)
- 🎵 **R&B** (R&B, soul, neo soul, funk, etc.)
- 🌎 **Latina** (reggaeton, salsa, regional mexican, banda, etc.)
- 🎺 **Jazz** (jazz, smooth jazz, bebop, fusion, etc.)
- 🎻 **Clásica** (classical, baroque, opera, symphony, etc.)
- 🤠 **Country** (country, bluegrass, alt-country, etc.)
- 🏝️ **Reggae** (reggae, dancehall, dub, ska, etc.)
- 🎭 **Otros** (indie, folk, punk, grunge, emo, etc.)
- 📦 **Misc** (canciones sin género identificable)

## 🔒 Seguridad

- **NUNCA** compartas tu archivo `.env`
- **NUNCA** subas tus credenciales a GitHub
- Agrega `.env` a tu `.gitignore` si usas Git

Ejemplo `.gitignore`:

```
.env
.cache
__pycache__/
*.pyc
```

## 🤝 Contribuir

¿Encontraste un bug o tienes una sugerencia? ¡Perfecto!

1. Agrega nuevos géneros a `genres_map.json`
2. Mejora el código en `main.py`
3. Reporta problemas o sugerencias

## 📝 Notas importantes

- Este bot usa **solo APIs oficiales de Spotify**
- **NO descarga música** ni rompe DRM
- Las playlists se crean en tu cuenta personal
- El bot puede tardar varios minutos con playlists muy grandes (1000+ canciones)
- Si ejecutas el bot múltiples veces sobre la misma playlist, evitará duplicados automáticamente

## 📄 Licencia

Proyecto de uso personal y educativo. Respeta los [Términos de Servicio de Spotify](https://developer.spotify.com/terms).

## 🆘 Soporte

Si tienes problemas:

1. Lee la sección de **Solución de problemas**
2. Verifica que tu `.env` esté configurado correctamente
3. Asegúrate de tener Python 3.10 o superior: `python --version`
4. Reinstala las dependencias: `pip install -r requirements.txt --upgrade`

---

**¡Disfruta organizando tu música! 🎵✨**