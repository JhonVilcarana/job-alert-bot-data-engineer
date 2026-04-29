import requests
import os
import time # Añadimos time para pausar entre mensajes largos

TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
CHAT_ID = os.environ.get('CHAT_ID')

def buscar_vacantes():
    print("🔍 Escaneando todas las combinaciones en Get on Board...")
    
    # 1. Definimos todas las combinaciones de búsqueda posibles
    terminos_busqueda = [
        "data engineer", 
        "data analyst", 
        "ingeniero de datos", 
        "analista de datos",
        "analytics engineer",
        "business intelligence"
    ]
    
    # 2. Usamos un diccionario para evitar duplicados. La llave será la URL de la oferta.
    ofertas_unicas = {}
    
    for termino in terminos_busqueda:
        # Formateamos el texto para la URL (cambia espacios por el símbolo +)
        query = termino.replace(" ", "+")
        url_api = f"https://www.getonbrd.com/api/v0/search/jobs?query={query}&per_page=20"
        
        try:
            respuesta = requests.get(url_api)
            datos = respuesta.json()
            
            for job in datos.get('data', []):
                try:
                    atributos = job.get('attributes', {})
                    titulo = atributos.get('title', '')
                    titulo_lower = titulo.lower()
                    
                    # --- FILTRO POSITIVO (Debe tener alguna de estas palabras) ---
                    palabras_clave = ['data', 'analyst', 'engineer', 'analytics', 'datos', 'bi', 'machine learning']
                    if not any(palabra in titulo_lower for palabra in palabras_clave):
                        continue 
                        
                    # --- FILTRO NEGATIVO (Excluir roles que se cruzan por error) ---
                    palabras_excluidas = ['full-stack', 'front-end', 'frontend', 'ux', 'ui', 'ios', 'android']
                    if any(palabra in titulo_lower for palabra in palabras_excluidas):
                        continue

                    empresa = atributos.get('company', {}).get('data', {}).get('attributes', {}).get('name', 'Empresa Confidencial')
                    url_job = job.get('links', {}).get('public_url', '')
                    
                    if not url_job:
                        continue
                        
                    es_remoto = atributos.get('remote', False)
                    modalidad = "Remoto 🌍" if es_remoto else "Presencial/Híbrido 🏢"
                    
                    texto_oferta = f"🔹 <b>{titulo}</b>\n🏢 {empresa} | {modalidad}\n🔗 <a href='{url_job}'>Aplicar aquí</a>"
                    
                    # Al guardar en el diccionario usando la URL como identificador, 
                    # si una oferta ya existía, simplemente se sobreescribe (cero duplicados).
                    ofertas_unicas[url_job] = texto_oferta
                    
                except Exception as e_interno:
                    continue 
                    
        except Exception as e:
            print(f"❌ Error al consultar '{termino}': {e}")
            
    # Convertimos las ofertas del diccionario a una lista simple
    return list(ofertas_unicas.values())

def enviar_telegram(mensaje):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        'chat_id': CHAT_ID,
        'text': mensaje,
        'parse_mode': 'HTML',
        'disable_web_page_preview': True
    }
    respuesta = requests.post(url, data=payload)
    if respuesta.status_code != 200:
        print(f"❌ Error de Telegram: {respuesta.text}")

# === EJECUCIÓN PRINCIPAL ===
vacantes_encontradas = buscar_vacantes()

if vacantes_encontradas:
    print(f"🚀 Se encontraron {len(vacantes_encontradas)} vacantes únicas.")
    
    # 3. Lógica para enviar en lotes (Chunking) para no romper los límites de Telegram
    tamaño_lote = 10  # Enviaremos 10 ofertas por cada mensaje
    
    for i in range(0, len(vacantes_encontradas), tamaño_lote):
        lote_actual = vacantes_encontradas[i:i + tamaño_lote]
        
        mensaje_final = f"🚀 <b>¡Vacantes masivas de Data! (Parte {i//tamaño_lote + 1})</b>\n\n"
        mensaje_final += "\n\n".join(lote_actual)
        
        enviar_telegram(mensaje_final)
        time.sleep(2) # Pausa de 2 segundos para que Telegram no nos bloquee por spam
        
    print("✅ ¡Todas las alertas enviadas con éxito!")
else:
    enviar_telegram("😴 Hoy escaneé todas las combinaciones posibles, pero no encontré vacantes nuevas.")
    print("✅ Proceso terminado sin vacantes.")
