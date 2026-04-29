import requests
import os
import time 

TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
CHAT_ID = os.environ.get('CHAT_ID')

def buscar_vacantes():
    print("🔍 Escaneando vacantes (Sin perfiles Senior y filtrando por Perú si es presencial)...")
    
    terminos_busqueda = [
        "data engineer", 
        "data analyst", 
        "ingeniero de datos", 
        "analista de datos",
        "analytics engineer",
        "business intelligence"
    ]
    
    ofertas_unicas = {}
    
    for termino in terminos_busqueda:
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
                    
                    # 1. Filtro Positivo: Solo roles de Data
                    palabras_clave = ['data', 'analyst', 'engineer', 'analytics', 'datos', 'bi', 'machine learning']
                    if not any(palabra in titulo_lower for palabra in palabras_clave):
                        continue 
                        
                    # 2. Filtro Negativo: Excluir roles que no son de Data
                    palabras_excluidas = ['full-stack', 'front-end', 'frontend', 'ux', 'ui', 'ios', 'android']
                    if any(palabra in titulo_lower for palabra in palabras_excluidas):
                        continue
                        
                    # 3. NUEVO FILTRO: Excluir perfiles Senior, Lead o Manager
                    # Usamos .split() para que 'sr' no coincida accidentalmente con letras dentro de otras palabras
                    palabras_titulo = titulo_lower.replace('-', ' ').split()
                    seniors = ['senior', 'sr', 'sr.', 'lead', 'manager', 'head', 'principal']
                    if any(s in palabras_titulo for s in seniors):
                        continue

                    # Extraer modalidad (Remoto o no)
                    es_remoto = atributos.get('remote', False)
                    
                    # 4. NUEVO FILTRO: Si es presencial o híbrido, DEBE ser en Perú
                    if not es_remoto:
                        # Convertimos toda la información de la vacante a texto para buscar el país o ciudad
                        datos_vacante = str(job).lower()
                        if 'peru' not in datos_vacante and 'perú' not in datos_vacante and 'lima' not in datos_vacante:
                            continue # Si no está en Perú o Lima, lo saltamos
                            
                    empresa = atributos.get('company', {}).get('data', {}).get('attributes', {}).get('name', 'Empresa Confidencial')
                    url_job = job.get('links', {}).get('public_url', '')
                    
                    if not url_job:
                        continue
                        
                    modalidad = "Remoto 🌍" if es_remoto else "Presencial/Híbrido en Perú 🇵🇪"
                    
                    texto_oferta = f"🔹 <b>{titulo}</b>\n🏢 {empresa} | {modalidad}\n🔗 <a href='{url_job}'>Aplicar aquí</a>"
                    
                    ofertas_unicas[url_job] = texto_oferta
                    
                except Exception as e_interno:
                    continue 
                    
        except Exception as e:
            print(f"❌ Error al consultar '{termino}': {e}")
            
    return list(ofertas_unicas.values())

def enviar_telegram(mensaje):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        'chat_id': CHAT_ID,
        'text': mensaje,
        'parse_mode': 'HTML',
        'disable_web_page_preview': True
    }
    requests.post(url, data=payload)

# === EJECUCIÓN PRINCIPAL ===
vacantes_encontradas = buscar_vacantes()

if vacantes_encontradas:
    print(f"🚀 Se encontraron {len(vacantes_encontradas)} vacantes únicas.")
    tamaño_lote = 10 
    
    for i in range(0, len(vacantes_encontradas), tamaño_lote):
        lote_actual = vacantes_encontradas[i:i + tamaño_lote]
        
        mensaje_final = f"🚀 <b>¡Vacantes filtradas (Junior/Mid)! (Parte {i//tamaño_lote + 1})</b>\n\n"
        mensaje_final += "\n\n".join(lote_actual)
        
        enviar_telegram(mensaje_final)
        time.sleep(2) 
        
    print("✅ ¡Todas las alertas enviadas con éxito!")
else:
    enviar_telegram("😴 Hoy apliqué los filtros estrictos (Sin Seniors, y presencial solo en Perú) pero no encontré vacantes nuevas.")
    print("✅ Proceso terminado sin vacantes.")
