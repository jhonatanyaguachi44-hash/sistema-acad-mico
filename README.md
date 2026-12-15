# Registro de estudiantes (Flask)

## Ejecutar localmente
1. Instale Python 3.
2. En la carpeta del proyecto, instale dependencias:
   `pip install -r requirements.txt`
3. Ejecute:
   `python app.py`
4. Abra `http://127.0.0.1:5000`.

## Iniciar con Gunicorn
`gunicorn app:app`

La aplicación utiliza la variable de entorno `PORT` para el puerto cuando se ejecuta directamente con Python. En Render, el comando de inicio solicitado es `gunicorn app:app`.

## Publicar en Render
- Cree un nuevo servicio web conectado al repositorio.
- Runtime: Python.
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`

No se utilizan rutas locales de una computadora. Los registros se mantienen en la sesión del navegador; para almacenamiento permanente se necesitaría una base de datos.
