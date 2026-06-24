from selenium import webdriver
# from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import undetected_chromedriver as uc
import time

def inicializar_driver():
    options = uc.ChromeOptions()
    # options.add_argument("--no-sandbox")
    # options.add_argument("--disable-dev-shm-usage")
    options.page_load_strategy = 'eager'
    
    print("Iniciando o WebDriver...")
    driver = uc.Chrome(options=options, version_main=148)
    driver.implicitly_wait(5) 
    return driver

def buscar_detalhes_ligapokemon(driver, nome, numero):
    """
    Navega até a LigaPokemon, busca pelo nome e número e clica no primeiro resultado.
    """
    driver.get("https://www.ligapokemon.com.br/")
    
    # força aremoção do banner flutuante
    try:
        driver.execute_script("""
            var bannerImg = document.getElementById('mainBannerFlutuante');
            if (bannerImg) {
                var popupDiv = bannerImg.closest('div[style*="fixed"], div[style*="absolute"]') || bannerImg.parentElement;
                if (popupDiv) popupDiv.remove();
                else bannerImg.remove();
            }
        """)
        time.sleep(0.5)
    except Exception:
        pass
    
    try:
        search_input = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "mainsearch"))
        )
        time.sleep(1)
        
        search_input = driver.find_element(By.ID, "mainsearch")
        
        #(Limitless usa "Basic " pras energias, LigaPokemon não)
        nome_busca = nome.replace("Basic ", "") if nome.startswith("Basic ") else nome
        
        # Formato de busca encontrado "nomedocard (numero"
        termo_busca = f"{nome_busca} ({numero}"
        search_input.clear()
        search_input.send_keys(termo_busca)
        
        if search_input.get_attribute('value') != termo_busca:
            time.sleep(1)
            search_input.clear()
            search_input.send_keys(termo_busca)

        xpath_item = f"//section[contains(@class, 'item') and .//*[contains(text(), '({numero}')]]"
        primeiro_resultado = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, xpath_item))
        )
        primeiro_resultado.click()
        
        # menor preço
        try:
            elemento_preco = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".price-mkp .min .price"))
            )
            preco_texto = elemento_preco.text.replace("R$", "").replace(".", "").replace(",", ".").strip()
            return float(preco_texto)
        except TimeoutException:
            return "Não encontrado na LigaPokemon"
            
    except TimeoutException:
        return "Não encontrado na LigaPokemon"
    except Exception:
        return "Não encontrado na LigaPokemon"

def acessar_primeiro_deck_do_ranking(driver):
    url_metagame = "https://limitlesstcg.com/decks"
    print(f"\n[1/3] Acessando a página de Metagame: {url_metagame}")
    driver.get(url_metagame)

    try:
        print("Aguardando a tabela de rankings carregar (máx 15s)...")

        seletor_deck = "table td a[href^='/decks/']"
        
        elemento_arquetipo = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, seletor_deck))
        )
        
        url_arquetipo = elemento_arquetipo.get_attribute("href")
        print(f"Arquétipo encontrado! Link de destino: {url_arquetipo}")
        
        return url_arquetipo

    except TimeoutException:
        print("Erro: A tabela demorou muito para carregar ou o site nos bloqueou.")
        
        return None

def extrair_cartas_base(driver, url_arquetipo):
    print(f"\n[2/3] Acessando estatísticas do arquétipo: {url_arquetipo}")
    driver.get(url_arquetipo)
    
    cartas_mapeadas = []

    try:
        print("Aguardando a seção de Core Cards carregar...")
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".core-card"))
        )

        elementos_core = driver.find_elements(By.CSS_SELECTOR, ".core-card")
        
        for elemento in elementos_core:
            texto_share = elemento.find_element(By.CSS_SELECTOR, ".share").text
            quantidade = texto_share.split(" ")[0]

            link_elemento = elemento.find_element(By.CSS_SELECTOR, "a.flex")
            url_detalhes = link_elemento.get_attribute("href")
            
            cartas_mapeadas.append({
                "quantidade": quantidade,
                "url": url_detalhes,
                "nome": ""
            })
            
        print(f"Mapeamento concluído! {len(cartas_mapeadas)} cartas encontradas.")
        print("\n[3/3] Iniciando a varredura individual de nomes...")

        deck_final = []
        
        for carta in cartas_mapeadas:
            driver.get(carta["url"])
            
            nome_elemento = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".card-text-name"))
            )
            
        # Buscar informações de coleção e número
            try:
                spans_detalhes = driver.find_elements(By.CSS_SELECTOR, ".prints-current-details span")
                if len(spans_detalhes) >= 2:
                    texto_colecao = spans_detalhes[0].text
                    if '(' in texto_colecao and ')' in texto_colecao:
                        carta["colecao"] = texto_colecao.split('(')[0].strip()
                    else:
                        carta["colecao"] = texto_colecao.strip()
                        
                    texto_numero = spans_detalhes[1].text
                    numero_bruto = texto_numero.split('·')[0].replace('#', '').strip()
                    carta["numero"] = numero_bruto.zfill(3) if numero_bruto.isdigit() else numero_bruto
                else:
                    carta["colecao"] = "N/A"
                    carta["numero"] = "N/A"
            except Exception:
                carta["colecao"] = "Erro"
                carta["numero"] = "Erro"
            
        # Valor em dolar
            try:
                preco_elemento = driver.find_elements(By.CSS_SELECTOR, ".card-price.usd")
                if preco_elemento:
                    preco_texto = preco_elemento[0].text.replace('$', '').strip()
                    preco_unitario = float(preco_texto) if preco_texto else 0.0
                else:
                    preco_unitario = 0.0
            except Exception:
                preco_unitario = 0.0
                
            quantidade = int(carta["quantidade"]) if str(carta["quantidade"]).isdigit() else 0
            preco_total = preco_unitario * quantidade
            
            carta["preco_unitario"] = preco_unitario
            carta["preco_total"] = preco_total
            carta["nome"] = nome_elemento.text
            
        # Busca na LigaPokemon
            energias_basicas = [
                "Grass Energy", "Fire Energy", "Water Energy", "Lightning Energy", 
                "Psychic Energy", "Fighting Energy", "Darkness Energy", "Metal Energy", 
                "Fairy Energy", "Basic Grass Energy", "Basic Fire Energy", "Basic Water Energy",
                "Basic Lightning Energy", "Basic Psychic Energy", "Basic Fighting Energy",
                "Basic Darkness Energy", "Basic Metal Energy", "Basic Fairy Energy"
            ]
            
            if carta["nome"] in energias_basicas:
                preco_brl = "Energia Básica (Ignorada)"
            else:
                preco_brl = buscar_detalhes_ligapokemon(driver, carta["nome"], carta["numero"])
            
            carta["preco_brl"] = preco_brl
            
            if isinstance(preco_brl, float):
                carta["preco_brl_total"] = preco_brl * quantidade
                brl_display = f"R$ {preco_brl:.2f} (Total BRL: R$ {carta['preco_brl_total']:.2f})"
            else:
                carta["preco_brl_total"] = 0.0
                brl_display = str(preco_brl)
                
            deck_final.append(carta)
            
            print(f"Descoberto: {carta['quantidade']}x {carta['nome']} ({carta['colecao']} #{carta['numero']}) | USD: ${preco_unitario:.2f} | BRL: {brl_display}")

        print("\nTodas as cartas foram identificadas com sucesso!")
        return deck_final

    except TimeoutException:
        print("Erro de carregamento durante a extração de cartas.")
        return []

if __name__ == "__main__":
    tempo_inicio = time.perf_counter()
    driver = inicializar_driver()
    
    try:
        url_do_deck = acessar_primeiro_deck_do_ranking(driver)
        
        if url_do_deck:
            minha_decklist = extrair_cartas_base(driver, url_do_deck)

            print("\n--- RESUMO DO DECK ---")
            valor_total_deck_usd = 0.0
            valor_total_deck_brl = 0.0
            for carta in minha_decklist:
                preco_uni = carta.get('preco_unitario', 0.0)
                preco_tot = carta.get('preco_total', 0.0)
                valor_total_deck_usd += preco_tot
                
                preco_brl = carta.get('preco_brl', "Não encontrado na LigaPokemon")
                preco_brl_tot = carta.get('preco_brl_total', 0.0)
                
                if isinstance(preco_brl, float):
                    valor_total_deck_brl += preco_brl_tot
                    brl_str = f"R$ {preco_brl:.2f} (Total BRL: R$ {preco_brl_tot:.2f})"
                else:
                    brl_str = str(preco_brl)
                    
                print(f"{carta['quantidade']}x {carta['nome']} ({carta.get('colecao', 'N/A')} #{carta.get('numero', 'N/A')}) - USD ${preco_uni:.2f} | {brl_str}")
            
            print(f"\nValor Total Estimado do Deck em USD: ${valor_total_deck_usd:.2f}")
            print(f"Valor Total Estimado do Deck em BRL: R$ {valor_total_deck_brl:.2f}")
            print("\n* Nota: As cartas de Energia Básica foram ignoradas da cotação BRL pois seus valores são irrelevantes na montagem do deck.")
        else:
            print("A execução foi interrompida pois não foi possível encontrar o deck inicial.")
            
    finally:
        print("\nEncerrando o driver...")
        driver.quit()

        tempo_fim = time.perf_counter()
        tempo_total = tempo_fim - tempo_inicio
        
        minutos = int(tempo_total // 60)
        segundos = tempo_total % 60
        print(f"\n⏱️ Tempo total de execução: {minutos}m {segundos:.2f}s")