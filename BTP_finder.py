#!/usr/bin/env python3
"""
Script per cercare BTP e BOT italiani con il miglior rendimento
per una specifica data di scadenza - VERSIONE CON CALCOLI AVANZATI

Include calcoli di:
- YTM (Yield to Maturity)
- Rendimento annuo semplice e composto (CAGR)
- Rendimenti netti (dopo tasse)
- Capital gain
"""

import requests
from datetime import datetime
from typing import List, Dict
import json
import os

def calcola_rendimento_a_scadenza(prezzo: float, valore_nominale: float, cedola_annua: float, 
                                   giorni_a_scadenza: int) -> Dict[str, float]:
    """
    Calcola il rendimento a scadenza (YTM - Yield to Maturity) e altri rendimenti
    
    Args:
        prezzo: Prezzo corrente del titolo
        valore_nominale: Valore nominale (di solito 100)
        cedola_annua: Tasso cedolare annuo (%)
        giorni_a_scadenza: Giorni rimanenti alla scadenza
    
    Returns:
        Dict con vari tipi di rendimento
    """
    anni_a_scadenza = giorni_a_scadenza / 365.0
    
    # Rendimento da capital gain (differenza prezzo-nominale)
    capital_gain = valore_nominale - prezzo
    rendimento_capitale_perc = (capital_gain / prezzo) * 100
    
    # Cedole totali fino a scadenza
    cedole_totali = (cedola_annua / 100) * valore_nominale * anni_a_scadenza
    
    # Rendimento totale (capital gain + cedole)
    rendimento_totale = capital_gain + cedole_totali
    rendimento_totale_perc = (rendimento_totale / prezzo) * 100
    
    # Rendimento annuo semplice
    if anni_a_scadenza > 0:
        rendimento_annuo_semplice = rendimento_totale_perc / anni_a_scadenza
    else:
        rendimento_annuo_semplice = 0
    
    # YTM approssimato (formula semplificata)
    # YTM ≈ [(Cedola annua + (Nominale - Prezzo) / Anni)] / [(Nominale + Prezzo) / 2] * 100
    if anni_a_scadenza > 0:
        cedola_annua_euro = (cedola_annua / 100) * valore_nominale
        ytm_approssimato = (
            (cedola_annua_euro + (capital_gain / anni_a_scadenza)) / 
            ((valore_nominale + prezzo) / 2)
        ) * 100
    else:
        ytm_approssimato = 0
    
    # Rendimento annuo composto (CAGR)
    if anni_a_scadenza > 0 and rendimento_totale_perc > -100:
        valore_finale = prezzo + rendimento_totale
        cagr = (((valore_finale / prezzo) ** (1 / anni_a_scadenza)) - 1) * 100
    else:
        cagr = 0
    
    return {
        'rendimento_capitale_perc': rendimento_capitale_perc,
        'cedole_totali_euro': cedole_totali,
        'rendimento_totale_euro': rendimento_totale,
        'rendimento_totale_perc': rendimento_totale_perc,
        'rendimento_annuo_semplice': rendimento_annuo_semplice,
        'ytm_approssimato': ytm_approssimato,
        'cagr': cagr,
        'anni_a_scadenza': anni_a_scadenza
    }

def valida_data(data_str: str) -> datetime:
    """Valida e converte la stringa data in oggetto datetime"""
    formati = ['%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y']
    
    for formato in formati:
        try:
            return datetime.strptime(data_str, formato)
        except ValueError:
            continue
    
    raise ValueError("Formato data non valido. Usa: GG/MM/AAAA, AAAA-MM-GG o GG-MM-AAAA")

def genera_dati_esempio() -> List[Dict]:
    """Genera dati di esempio realistici con varie date di scadenza"""
    return [
        # Titoli che scadono nel 2027
        {
            "tipo": "BTP",
            "isin": "IT0005436693",
            "scadenza": "01/03/2027",
            "cedola": 3.50,
            "rendimento": 3.25,
            "prezzo": 101.20
        },
        {
            "tipo": "BTP",
            "isin": "IT0005518482",
            "scadenza": "01/06/2027",
            "cedola": 3.85,
            "rendimento": 3.45,
            "prezzo": 102.10
        },
        {
            "tipo": "BOT",
            "isin": "IT0005577686",
            "scadenza": "28/02/2027",
            "cedola": 0.00,
            "rendimento": 3.20,
            "prezzo": 97.80
        },
        {
            "tipo": "BTP",
            "isin": "IT0005466013",
            "scadenza": "01/02/2027",
            "cedola": 3.25,
            "rendimento": 3.18,
            "prezzo": 100.50
        },
        {
            "tipo": "BTP",
            "isin": "IT0005534547",
            "scadenza": "15/01/2027",
            "cedola": 3.00,
            "rendimento": 3.10,
            "prezzo": 99.80
        },
        {
            "tipo": "BTP",
            "isin": "IT0005424253",
            "scadenza": "01/05/2027",
            "cedola": 4.00,
            "rendimento": 3.55,
            "prezzo": 103.50
        },
        {
            "tipo": "BOT",
            "isin": "IT0005580631",
            "scadenza": "31/03/2027",
            "cedola": 0.00,
            "rendimento": 3.22,
            "prezzo": 97.65
        },
        # Titoli che scadono nel 2026
        {
            "tipo": "BOT",
            "isin": "IT0005568859",
            "scadenza": "15/12/2026",
            "cedola": 0.00,
            "rendimento": 3.15,
            "prezzo": 98.50
        },
        {
            "tipo": "BTP",
            "isin": "IT0005462058",
            "scadenza": "01/08/2026",
            "cedola": 2.80,
            "rendimento": 2.95,
            "prezzo": 99.50
        },
        {
            "tipo": "BTP",
            "isin": "IT0005527319",
            "scadenza": "01/12/2026",
            "cedola": 3.35,
            "rendimento": 3.08,
            "prezzo": 100.80
        },
        {
            "tipo": "BTP",
            "isin": "IT0005445632",
            "scadenza": "15/11/2026",
            "cedola": 3.15,
            "rendimento": 3.05,
            "prezzo": 100.20
        },
        {
            "tipo": "BOT",
            "isin": "IT0005556891",
            "scadenza": "30/09/2026",
            "cedola": 0.00,
            "rendimento": 3.00,
            "prezzo": 98.80
        },
        # Titoli che scadono dopo la data (per testare il filtro)
        {
            "tipo": "BTP",
            "isin": "IT0005612345",
            "scadenza": "15/07/2027",
            "cedola": 3.90,
            "rendimento": 3.60,
            "prezzo": 102.50
        },
        {
            "tipo": "BTP",
            "isin": "IT0005623456",
            "scadenza": "01/09/2027",
            "cedola": 4.10,
            "rendimento": 3.75,
            "prezzo": 104.00
        }
    ]

def input_manuale_titoli() -> List[Dict]:
    """Permette all'utente di inserire manualmente i titoli"""
    titoli = []
    
    print("\n📝 INSERIMENTO MANUALE TITOLI")
    print("=" * 80)
    print("Puoi inserire i dati dei titoli che trovi su:")
    print("  - https://www.rendimentibtp.it/")
    print("  - https://www.borsaitaliana.it/borsa/obbligazioni/mot/btp/lista.html")
    print("  - Il sito del tuo broker")
    print("=" * 80)
    
    while True:
        print(f"\n--- Titolo #{len(titoli) + 1} ---")
        
        # Tipo
        while True:
            tipo = input("Tipo (BTP/BOT) [premi INVIO per terminare]: ").strip().upper()
            if not tipo:
                return titoli
            if tipo in ['BTP', 'BOT']:
                break
            print("❌ Tipo non valido. Usa BTP o BOT")
        
        # ISIN
        isin = input("ISIN (es. IT0005436693): ").strip().upper()
        
        # Scadenza
        while True:
            scadenza = input("Scadenza (GG/MM/AAAA): ").strip()
            try:
                valida_data(scadenza)
                break
            except ValueError:
                print("❌ Data non valida. Usa formato GG/MM/AAAA")
        
        # Cedola
        while True:
            try:
                cedola = float(input("Cedola % (0 per BOT): ").strip().replace(',', '.'))
                break
            except ValueError:
                print("❌ Inserisci un numero valido")
        
        # Rendimento
        while True:
            try:
                rendimento = float(input("Rendimento % (es. 3.25): ").strip().replace(',', '.'))
                break
            except ValueError:
                print("❌ Inserisci un numero valido")
        
        # Prezzo
        while True:
            try:
                prezzo = float(input("Prezzo (es. 101.20): ").strip().replace(',', '.'))
                break
            except ValueError:
                print("❌ Inserisci un numero valido")
        
        titolo = {
            'tipo': tipo,
            'isin': isin,
            'scadenza': scadenza,
            'cedola': cedola,
            'rendimento': rendimento,
            'prezzo': prezzo
        }
        
        titoli.append(titolo)
        print(f"✅ Titolo aggiunto: {tipo} - {isin} - Rendimento {rendimento}%")
        
        continua = input("\nAltro titolo? (s/n): ").strip().lower()
        if continua != 's':
            break
    
    return titoli

def carica_da_file(filepath: str) -> List[Dict]:
    """Carica titoli da file JSON"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Errore nel caricamento del file: {e}")
        return []

def scegli_fonte_dati() -> List[Dict]:
    """Permette all'utente di scegliere la fonte dati"""
    print("\n📊 SCEGLI FONTE DATI")
    print("=" * 80)
    print("1. Dati di esempio (sempre disponibili)")
    print("2. Inserimento manuale (inserisci tu i dati)")
    print("3. Carica da file JSON")
    print("=" * 80)
    
    while True:
        scelta = input("\nScelta (1-3): ").strip()
        
        if scelta == '1':
            print("\n✅ Utilizzo dati di esempio")
            return genera_dati_esempio()
        
        elif scelta == '2':
            titoli = input_manuale_titoli()
            if not titoli:
                print("\n⚠️  Nessun titolo inserito. Uso dati di esempio.")
                return genera_dati_esempio()
            return titoli
        
        elif scelta == '3':
            filepath = input("\nPercorso file JSON: ").strip()
            titoli = carica_da_file(filepath)
            if not titoli:
                print("\n⚠️  File non valido. Uso dati di esempio.")
                return genera_dati_esempio()
            return titoli
        
        else:
            print("❌ Scelta non valida")

def filtra_per_scadenza(titoli: List[Dict], data_scadenza: datetime, giorni_tolleranza: int = 90) -> List[Dict]:
    """
    Filtra i titoli che scadono ALLA DATA O PRIMA della data obiettivo.
    Ordina per vicinanza alla data obiettivo (più vicini = migliori)
    """
    titoli_filtrati = []
    
    for titolo in titoli:
        try:
            scadenza_titolo = datetime.strptime(titolo['scadenza'], '%d/%m/%Y')
            
            # Calcola la differenza in giorni (positiva se prima, negativa se dopo)
            diff_giorni = (data_scadenza - scadenza_titolo).days
            
            # IMPORTANTE: Accetta solo titoli che scadono ALLA DATA O PRIMA
            # diff_giorni >= 0 significa che la scadenza è <= data obiettivo
            # diff_giorni <= giorni_tolleranza per rispettare la tolleranza
            if diff_giorni >= 0 and diff_giorni <= giorni_tolleranza:
                titolo['giorni_differenza'] = diff_giorni
                titolo['scadenza_datetime'] = scadenza_titolo
                titoli_filtrati.append(titolo)
        except (ValueError, KeyError):
            continue
    
    # Ordina per vicinanza alla data (quelli più vicini prima)
    titoli_filtrati.sort(key=lambda x: x['giorni_differenza'])
    
    return titoli_filtrati

def ordina_per_rendimento(titoli: List[Dict]) -> List[Dict]:
    """Ordina i titoli per rendimento decrescente"""
    return sorted(titoli, key=lambda x: x.get('rendimento', 0), reverse=True)

def stampa_risultati(titoli: List[Dict], data_cercata: datetime, num_alternative: int):
    """Stampa i risultati in modo formattato con calcoli dettagliati dei rendimenti"""
    if not titoli:
        print(f"\n❌ Nessun titolo trovato che scada entro il {data_cercata.strftime('%d/%m/%Y')}")
        print("   Prova ad aumentare il periodo di tolleranza (giorni).")
        return
    
    # Limita al numero di alternative richieste
    titoli_da_mostrare = titoli[:num_alternative]
    
    print(f"\n✅ Trovati {len(titoli)} titoli che scadono entro il {data_cercata.strftime('%d/%m/%Y')}")
    print(f"📊 Mostro le migliori {len(titoli_da_mostrare)} alternative (ordinate per rendimento)")
    print("=" * 110)
    
    for i, titolo in enumerate(titoli_da_mostrare, 1):
        # Calcola quanti giorni PRIMA della data obiettivo scade il titolo
        giorni_prima = titolo['giorni_differenza']
        
        if giorni_prima == 0:
            info_scadenza = "SCADE ESATTAMENTE ALLA DATA RICHIESTA!"
        else:
            info_scadenza = f"{giorni_prima} giorni PRIMA della data richiesta"
        
        print(f"\n🏆 #{i} - {titolo['tipo']} - Rendimento Lordo: {titolo['rendimento']:.2f}%")
        print(f"   ISIN:      {titolo['isin']}")
        print(f"   Scadenza:  {titolo['scadenza']} ({info_scadenza})")
        print(f"   Cedola:    {titolo['cedola']:.2f}%")
        print(f"   Prezzo:    {titolo['prezzo']:.2f}")
        
        # Calcola rendimenti dettagliati
        giorni_alla_scadenza = (titolo['scadenza_datetime'] - datetime.now()).days
        
        if giorni_alla_scadenza > 0:
            rendimenti = calcola_rendimento_a_scadenza(
                prezzo=titolo['prezzo'],
                valore_nominale=100.0,
                cedola_annua=titolo['cedola'],
                giorni_a_scadenza=giorni_alla_scadenza
            )
            
            print(f"\n   📈 ANALISI RENDIMENTI (su investimento di €10.000):")
            print(f"   ├─ Giorni a scadenza: {giorni_alla_scadenza} giorni ({rendimenti['anni_a_scadenza']:.2f} anni)")
            print(f"   ├─ Rendimento da capital gain: {rendimenti['rendimento_capitale_perc']:+.2f}% " +
                  f"(€{(rendimenti['rendimento_capitale_perc'] * 100):.2f})")
            
            if titolo['cedola'] > 0:
                print(f"   ├─ Cedole totali incassate: €{rendimenti['cedole_totali_euro']:.2f} " +
                      f"({rendimenti['cedole_totali_euro'] * 100:.2f} su €10.000)")
            
            print(f"   ├─ Rendimento totale: {rendimenti['rendimento_totale_perc']:+.2f}% " +
                  f"(€{(rendimenti['rendimento_totale_perc'] * 100):+.2f})")
            print(f"   ├─ Rendimento annuo semplice: {rendimenti['rendimento_annuo_semplice']:.2f}%")
            print(f"   ├─ YTM (Yield to Maturity): {rendimenti['ytm_approssimato']:.2f}%")
            print(f"   └─ CAGR (rendimento annuo composto): {rendimenti['cagr']:.2f}%")
            
            # Calcolo al netto delle tasse (12.5% sui titoli di stato italiani)
            rendimento_netto_perc = rendimenti['rendimento_totale_perc'] * 0.875  # 87.5%
            rendimento_annuo_netto = rendimenti['rendimento_annuo_semplice'] * 0.875
            ytm_netto = rendimenti['ytm_approssimato'] * 0.875
            
            print(f"\n   💰 RENDIMENTI NETTI (dopo tasse 12.5%):")
            print(f"   ├─ Rendimento totale netto: {rendimento_netto_perc:+.2f}% " +
                  f"(€{(rendimento_netto_perc * 100):+.2f})")
            print(f"   ├─ Rendimento annuo netto: {rendimento_annuo_netto:.2f}%")
            print(f"   └─ YTM netto: {ytm_netto:.2f}%")
        
        print("-" * 110)
    
    if len(titoli) > num_alternative:
        print(f"\n💡 Ci sono altre {len(titoli) - num_alternative} alternative disponibili")
        mostra_altre = input("   Vuoi visualizzarle tutte? (s/n): ").strip().lower()
        if mostra_altre == 's':
            print("\n" + "=" * 110)
            for i, titolo in enumerate(titoli[num_alternative:], num_alternative + 1):
                giorni_prima = titolo['giorni_differenza']
                info_scadenza = "SCADE ESATTAMENTE ALLA DATA!" if giorni_prima == 0 else f"{giorni_prima} giorni prima"
                
                giorni_alla_scadenza = (titolo['scadenza_datetime'] - datetime.now()).days
                if giorni_alla_scadenza > 0:
                    rendimenti = calcola_rendimento_a_scadenza(
                        prezzo=titolo['prezzo'],
                        valore_nominale=100.0,
                        cedola_annua=titolo['cedola'],
                        giorni_a_scadenza=giorni_alla_scadenza
                    )
                    ytm_netto = rendimenti['ytm_approssimato'] * 0.875
                    
                    print(f"\n#{i} - {titolo['tipo']} - Rendimento: {titolo['rendimento']:.2f}% | YTM: {rendimenti['ytm_approssimato']:.2f}% (netto: {ytm_netto:.2f}%)")
                    print(f"   ISIN: {titolo['isin']} | Scadenza: {titolo['scadenza']} ({info_scadenza})")
                    print(f"   Cedola: {titolo['cedola']:.2f}% | Prezzo: {titolo['prezzo']:.2f}")
                    print(f"   Rend. totale: {rendimenti['rendimento_totale_perc']:+.2f}% | Rend. annuo: {rendimenti['rendimento_annuo_semplice']:.2f}%")
                    print("-" * 110)

def main():
    """Funzione principale"""
    print("=" * 110)
    print("🇮🇹  RICERCA BTP E BOT CON CALCOLO RENDIMENTI AVANZATO")
    print("=" * 110)
    
    # Scegli fonte dati
    titoli = scegli_fonte_dati()
    
    if not titoli:
        print("\n❌ Nessun titolo disponibile")
        return
    
    print(f"\n✅ Caricati {len(titoli)} titoli")
    
    # Richiedi la data di scadenza
    while True:
        data_input = input("\n📅 Inserisci la data di scadenza desiderata (GG/MM/AAAA): ").strip()
        
        try:
            data_scadenza = valida_data(data_input)
            break
        except ValueError as e:
            print(f"❌ Errore: {e}")
    
    # Richiedi la tolleranza in giorni
    while True:
        tolleranza_input = input("\n⏱️  Inserisci la tolleranza in giorni (default: 90): ").strip()
        
        if not tolleranza_input:
            giorni_tolleranza = 90
            break
        
        try:
            giorni_tolleranza = int(tolleranza_input)
            if giorni_tolleranza < 0:
                print("❌ La tolleranza deve essere un numero positivo")
                continue
            break
        except ValueError:
            print("❌ Inserisci un numero valido")
    
    # Richiedi il numero di alternative da mostrare
    while True:
        num_input = input("\n🔢 Quante alternative vuoi visualizzare? (default: 5): ").strip()
        
        if not num_input:
            num_alternative = 5
            break
        
        try:
            num_alternative = int(num_input)
            if num_alternative <= 0:
                print("❌ Il numero deve essere maggiore di 0")
                continue
            break
        except ValueError:
            print("❌ Inserisci un numero valido")
    
    print(f"\n🔍 Cerco titoli che scadono ENTRO il {data_scadenza.strftime('%d/%m/%Y')} (max {giorni_tolleranza} giorni prima)...")
    print("⏳ Attendere...\n")
    
    # Filtra per scadenza
    titoli_filtrati = filtra_per_scadenza(titoli, data_scadenza, giorni_tolleranza)
    
    # Ordina per rendimento
    titoli_ordinati = ordina_per_rendimento(titoli_filtrati)
    
    # Stampa risultati
    stampa_risultati(titoli_ordinati, data_scadenza, num_alternative)
    
    # Opzione per salvare i risultati
    if titoli_ordinati:
        salva = input("\n💾 Vuoi salvare i risultati in un file JSON? (s/n): ").strip().lower()
        if salva == 's':
            nome_file = f"btp_bot_{data_scadenza.strftime('%Y%m%d')}.json"
            with open(nome_file, 'w', encoding='utf-8') as f:
                json.dump(titoli_ordinati, f, indent=2, ensure_ascii=False, default=str)
            print(f"✅ Risultati salvati in: {nome_file}")
    
    print("\n" + "=" * 110)
    print("\n💡 LEGENDA RENDIMENTI:")
    print("   • Rendimento Lordo: Quello dichiarato dal mercato")
    print("   • YTM (Yield to Maturity): Rendimento annuo se tieni il titolo fino a scadenza")
    print("   • CAGR: Rendimento annuo composto (interesse composto)")
    print("   • Rendimento Netto: Dopo tasse 12.5% sui titoli di stato italiani")
    print("   • Capital Gain: Guadagno/perdita dalla differenza prezzo-nominale")
    print("\n💰 NOTA FISCALE:")
    print("   I titoli di stato italiani sono tassati al 12.5% (non 26% come altri strumenti)")
    print("\n📊 SUGGERIMENTI:")
    print("   • Per dati reali aggiornati, visita https://www.rendimentibtp.it/")
    print("   • Per maggiori info: https://www.borsaitaliana.it/")
    print("   • Consulta il tuo broker per prezzi di mercato in tempo reale")
    print("   • I calcoli sono approssimativi - consulta un professionista per investimenti reali")
    print("=" * 110)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Operazione annullata dall'utente")
    except Exception as e:
        print(f"\n❌ Errore imprevisto: {e}")
