import requests

# Tus credenciales exactas (¡Ojo! Cuando subamos esto a GitHub las ocultaremos)
TELEGRAM_TOKEN = '8629682449:AAEGZFHp40RjmJJ6AfzB8LWhA2oMdDIozF0'
CHAT_ID = '1681904001'

def buscar_vacantes():
    print("🔍 Buscando vacantes en Get on Board...")
    # Buscamos roles de Data Engineer
    url_api = "https://www.getonbrd.com/api/v0/search/jobs?query=data+engineer&per_page=10"
    
    try:
        respuesta = requests.get(url_api)
        datos = respuesta.json()
        
        ofertas = []
        for job in datos.get('data', []):
            try:
                # Extracción segura de datos
                atributos = job.get('attributes', {})
                titulo = atributos.get('title', 'Vacante de Data')
                
                # --- FILTRO DE CALIDAD DE DATOS (Data Quality) ---
                # Si el título no contiene palabras clave, saltamos a la siguiente oferta
                titulo_lower = titulo.lower()
                if 'data' not in titulo_lower and 'engineer' not in titulo_lower and 'analyst' not in titulo_lower:
                    continue 
                # -------------------------------------------------
                
                empresa_data = atributos.get('company', {}).get('data', {})
                empresa = empresa_data.get('attributes', {}).get('name', 'Empresa Confidencial')
                
                links = job.get('links', {})
                url_job = links.get('public_url', 'https://www.getonbrd.com/')
                
                es_remoto = atributos.get('remote', False)
                modalidad = "Remoto 🌍" if es_remoto else "Presencial/Híbrido 🏢"
                
                texto_oferta = f"🔹 <b>{titulo}</b>\n🏢 {empresa} | {modalidad}\n🔗 <a href='{url_job}'>Aplicar aquí</a>"
                ofertas.append(texto_oferta)
                
            except Exception as e_interno:
                print(f"⚠️ Me salté una oferta por un formato extraño: {e_interno}")
                continue 
                
        return ofertas
    except Exception as e:
        print(f"❌ Error general al consultar la API: {e}")
        return []

def enviar_telegram(mensaje):
    print("📲 Enviando mensaje a Telegram...")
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
    mensaje_final = "🚀 <b>¡Nuevas vacantes filtradas para tu perfil!</b>\n\n"
    mensaje_final += "\n\n".join(vacantes_encontradas)
    
    enviar_telegram(mensaje_final)
    print("✅ ¡Alerta enviada con éxito! Revisa tu Telegram.")
else:
    enviar_telegram("😴 Hoy no encontré vacantes nuevas con tu perfil.")
    print("✅ Proceso terminado sin vacantes.")