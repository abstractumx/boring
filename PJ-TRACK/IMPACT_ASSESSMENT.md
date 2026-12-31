# Impact assessment: la giostra gira?

**Data:** 2026-12-31 · **Perimetro:** tutto il progetto (console, BoringDAO, bridge, PizzaForge) · **Metodo:** lettura del codice, test, build e prove dalla console. Nessun ciclo reale dell'orchestrator è stato lanciato: zero spesa API.

In questa fase non ho corretto i difetti elencati: prima l'elenco, poi decidi tu. Le sole correzioni applicate oggi riguardano il lavoro sulla console e sono indicate nella sezione 4.

Gravità: **P0** blocca il giro · **P1** dà un risultato sbagliato o fuorviante · **P2** ordine e manutenzione.

> **Aggiornamento, sera del 31-12 (Fase 1).** Il documento sotto fotografa lo stato prima delle correzioni. Da allora:
> - **Founder → Orchestrator DAO → tavolo** (§2.2, §2.3): ora il ciclo parte all'invio, limitato a quel messaggio; ogni posto risponde una volta; chi fallisce viene richiamato da solo. Corretti G-19, G-59, G-60.
> - **Costi**: tetto per ciclo (1 USD) e giornaliero controllati prima di ogni chiamata; il costo reale va nel registro, unica fonte della console.
> - **Avvio**: `make up` (con la chiave), `make console` (senza), `make down`.
> - **Due difetti nuovi, trovati e corretti**: l'API leggeva `.env` da sola tramite Flask (G-74); l'API accettava richieste da qualunque sito aperto nel browser (G-75).
> - **Non ancora fatto**: la prima prova con l'API reale; discussione e decisione del tavolo (§2.3); canale unico DAO ⇄ Forge (§2.4); bake misurato (§2.5); consegna (§2.6).
>
> Stato vivo e registro dei difetti: [TRACKER.md](TRACKER.md).

---

## 1. Verdetto

Oggi gira il primo tratto: scrivi all'Orchestrator DAO o al tavolo e il messaggio arriva. Da lì in poi ogni tratto si ferma o gira solo a mano.

| # | Tratto della giostra | Stato | Perché |
|---|---|---|---|
| 1 | Founder → Orchestrator DAO (scrivere dalla console) | ✅ gira | Provato oggi: due messaggi scritti in inbox come ACP v1 e mostrati «in attesa di risposta». |
| 2 | Orchestrator DAO → tavolo C-level → risposte | ◐ solo a mano, con due difetti | Nessuno avvia il ciclo (D-019 vieta i daemon). Un ciclo reale va in errore (G-59) e rifà 11 task vecchi (G-60). Verificato il 12-13 solo con un modello finto. |
| 3 | I C-level si parlano e decidono | ❌ non esiste | Sul bus ci sono solo domande del Founder e risposte parallele al Founder. Nessun messaggio da C-level a C-level, nessun passo di decisione. |
| 4 | Veti (CFO, CISO, CRO, Legal) | ❌ non scattano | Gli script di veto partono solo da `scheduler.sh`, che non gira più. Le regole M3 non sono iniziate. |
| 5 | Orchestrator DAO → Orchestrator Forge | ❌ non parte | Anche la consegna a PizzaForge parte solo da `scheduler.sh`. Su 7 tipi di messaggio che attraversano il confine, 1 rispetta la regola dei due orchestrator (D-023). |
| 6 | Bake in PizzaForge | ◐ gira, ma il risultato non è affidabile | Token non misurati, qualità auto-dichiarata, merge finto, punteggio calcolato da costanti, nessun repo di cottura. |
| 7 | Consegna → accetta o rifiuta | ❌ non esiste | Nessuna schermata per accettare o rifiutare una pizza (G-41). |
| 8 | Costi | ❌ non misurati | `cost_logs/` è vuota: budget e usage mostrano 0 o numeri fissi. |

---

## 2. Cosa ho trovato

### 2.1 Ambiente

| ID | Problema | Prova | Grav. | Correzione proposta |
|---|---|---|---|---|
| F-2 | I due launch agent vecchi sono ancora caricati e falliscono a ogni avvio | `launchctl list`: `com.boringdao.orchestrator` uscita 78, `com.pizzaforge.chef` uscita 1 | P1 | Azione tua: il comando è in TRACKER §3 (F-2). |
| G-61 | Il repo è stato spostato di nuovo: l'installazione del venv puntava a `~/Developer/coding/boring`, e `pytest` non caricava 6 moduli | Errore `No module named 'kitchen'` a inizio sessione. **Corretto oggi** con `python -m pip install -e .` | P1 | Resta `.venv/bin/pip` con il percorso vecchio (`~/Desktop/coding/boring`): ricostruire il venv con `make up` (M5). |
| — | Tutto il lavoro dal 13-12 non è in git | `git status`: 18 file modificati, 5 rimossi, 9 voci nuove. `.codex/` e `AGENTS.md` non vengono da questa sessione | P1 | Domande F1 e F3. |
| — | I test non coprono un giro reale | 61 test verdi, ma nessuno esegue un ciclo dell'orchestrator, il bridge o un bake da capo a fondo | P1 | Test E2E in M1 e M5. Il test sui costi non copre la chiamata rotta di G-59. |

### 2.2 Founder → Orchestrator DAO

| ID | Problema | Prova | Grav. | Correzione proposta |
|---|---|---|---|---|
| G-59 | Il ciclo va in errore dopo la chiamata a pagamento | `orchestrator_runner.py:371` chiama `log_cost(tokens=…)`; la funzione a riga 385 vuole `usage` | P0 | Passare `response.usage`. Una riga e un test. |
| G-60 | Ogni ciclo rifà tutti i task vecchi | 11 `TASK_REQUEST` in inbox, nessuno stato «fatto»: circa 44 chiamate a ciclo | P0 | Ciclo di vita dell'inbox `new/ → processing/ → done/` (M1). |
| G-64 (nuovo) | Nessuno avvia il ciclo | D-019 ha tolto i daemon; le risposte arrivano solo lanciando a mano `orchestrator_runner.py --inbox-cycle` | P0 | Domanda F4. |
| G-42 | L'intestazione e Overview mostrano uno stato fermo a maggio | `workflow_state/orchestrator_status.json` del 17-05 e `current_cycle.json` del 16-05: da lì vengono «Busy» e i «26 in the inbox» della barra di stato (i file in inbox sono 28) | P1 | Calcolare lo stato dal bus al momento, non da file scritti dai daemon. |
| G-56 | 21 messaggi vecchi senza mittente o destinatario | `/api/table`: 21 messaggi fuori dal tavolo, 23 mostrati | P1 | Domanda F10. |

### 2.3 Tavolo C-level

| ID | Problema | Prova | Grav. | Correzione proposta |
|---|---|---|---|---|
| G-70 (nuovo) | I C-level non si parlano e nessuno chiude la decisione | I 23 messaggi del tavolo sono tutti Founder → posto oppure posto → Founder | P1 | Domande F6 e F7. |
| G-31 | L'approvazione è fatta da 3 revisioni LLM, senza Legal | `orchestrator_runner.py:286`: `council_agents = ["cfo", "ciso", "cro"]` | P1 | Regole prima, LLM solo nei casi dubbi (D-014, M3); Legal dentro. |
| G-69 (nuovo) | Una risposta del CFO contiene chiamate a strumenti inventate | `war_room/response_cfo_msg-2026-05-17T20-02-13.json`: testo `<tool_call>` scritto dal modello, che non ha strumenti | P2 | Dire nel prompt di sistema che non ci sono strumenti, oppure darglieli (D-019: subagent). |
| — | Legal non è mai stato provato | Ha prompt ed è nel gruppo `council`; nessuna risposta sul bus | P2 | Coprirlo nel primo ciclo reale. |
| — | Le escalation non hanno una vista | `alerts/` è vuota; la barra di stato mostra solo il conteggio | P1 | Tab «Alerts» in Round Table quando esisterà la prima escalation (M3). |

### 2.4 Orchestrator DAO ⇄ Orchestrator Forge

| ID | Problema | Prova | Grav. | Correzione proposta |
|---|---|---|---|---|
| G-63 (nuovo) | La regola dei due orchestrator (D-023) non è nel codice: 6 messaggi su 7 attraversano il confine in altro modo | `PIZZA_REQUEST`: ceo o cto → maestro (`dispatch_to_maestro.py:32-53`). `PIZZA_CANCELLED`: cfo, ciso, cro → maestro (`cfo_budget_enforcement.py:99-102` e gemelli). `PIZZA_ALERT`: maestro → cfo (`bridge/bridge.py:164-167`). `PIZZA_COMPLETED`: maestro → qa_verifier (`bridge/bridge.py:110-113`). `COST_ESTIMATE_REQUEST`: pizzaforge → cfo (`kitchen/dao_bridge/bridge.py:201-203`). Solo `PIZZA_STATUS` va da maestro a orchestrator | P0 | Un solo modulo bridge in cui mittente e destinatario sono sempre i due orchestrator (M1). Domanda F8. |
| G-64 | Consegna a PizzaForge e veti non partono mai | `dispatch_to_maestro.py` e i tre `*_enforcement.py` sono chiamati solo da `scheduler.sh:58-63`; `orchestrator_runner.py` non li chiama | P0 | Portarli dentro il ciclo dell'Orchestrator DAO. |
| G-65 (nuovo) | `PIZZA_COMPLETED` è scritto da due moduli diversi | `bridge/bridge.py:112-113` (maestro → `qa_verifier`) e `kitchen/main.py:71-72` (pizzaforge → `qa-verifier`) | P1 | Un solo scrittore (M1). |
| G-66 (nuovo) | PizzaForge prende ordini fuori dal canale | `chef cancel` scrive `PIZZA_CANCELLED` con `cancelled_by: founder` e senza destinatario (`kitchen/main.py:811-820`); `poll_for_message` consuma i file per nome, senza guardare il destinatario (`kitchen/dao_bridge/bridge.py:329-339`) | P1 | Domanda F9. |
| — | `FEATURE_REQUEST` e `GOVERNANCE_DECISION` non esistono | Compaiono solo nella tabella dei tipi di `comms.py`; nessun codice li scrive o li legge | P0 | Sono i due messaggi che fanno partire il flusso Beta 1 (M1). |
| G-18, G-19 | Tre protocolli di innesco, inbox senza ciclo di vita | Invariati | P0 / P1 | M1. |

### 2.5 Bake

| ID | Problema | Prova | Grav. | Correzione proposta |
|---|---|---|---|---|
| G-67 (nuovo) | Il controllo costi del CFO nel bake non viene mai eseguito | `bake_graph.py:85-86` e `196-199`: dopo il punteggio si va a `spawn_devs` o `aar`; nessun arco entra in `cfo_gate` | P1 | Con D-023 il budget approvato arriva già dentro `PIZZA_REQUEST`: togliere il nodo. |
| G-68 (nuovo) | Il punteggio che decide se cuocere è calcolato da costanti | `bake_graph.py:172-174`: costo = 60% del tetto, tempo = 70%, qualità = 95% dell'obiettivo, qualunque cosa dicano i consulenti | P0 | Usare le stime dei consulenti, o togliere il punteggio finché non è misurato (M2). |
| D-018 | Lo stop a 120K token non è applicato | Il tetto è letto (`kitchen/main.py:225`) ma usato solo per le stime; i token non sono misurati (G-10) | P0 | M2. |
| G-21 | Un crash perde il bake | `kitchen/checkpointer.py:26`: `MemorySaver()` | P1 | `SqliteSaver` (M2). |
| G-29 | Manca il repo di cottura | Nessun `pizza-sandbox` in `~/Developer` | P0 | Domanda F11. |
| G-10, G-11, G-12, G-62 | Token non misurati, qualità auto-dichiarata, merge finto, sviluppatori in sequenza | Invariati | P0 / P1 | M2. |

### 2.6 Consegna, costi, documenti

| ID | Problema | Prova | Grav. | Correzione proposta |
|---|---|---|---|---|
| G-41 | Non puoi accettare o rifiutare una pizza dalla console | Nessun endpoint né schermata | P0 | Schermata diff + revisione + Accetta/Rifiuta (M4), sempre attraverso l'Orchestrator DAO. |
| G-32 | Nessun registro dei costi | `cost_logs/`: 0 file; `orchestrator_reports/`: 0 file | P0 | Domanda F12. |
| G-42 | Pannelli con numeri fissi | `/api/governance` e `/api/pizzaforge` restituiscono costanti (`founder_dashboard_server.py:79`, `:117`); «Cache hit rate 99.8%» è scritto a mano in `UsagePage.tsx:171` e `:272` | P1 | Solo dati vivi, o togliere il pannello (M4). |
| G-07 | CLAUDE.md non descrive ciò che gira | Dice 16 agenti (le cartelle sono 15, la console ne conta 38 con i sotto-agenti); report giornaliero alle 17:00 UTC (0 file); un «Brainstorming agent» che non ha cartella; la regola dei 5K token «bloccante» (non applicata da nessun codice); ultimo aggiornamento 2025-05-15 | P1 | Domanda F15. Ogni agente lo legge per primo. |
| — | Beta 1 è in ritardo | Obiettivo 2026-11-25; oggi 2026-12-31; avanzamento circa 12% | P1 | Domanda F14. |

---

## 3. Piano di domande

### 3.1 Domande a cui ho già risposto

| # | Domanda | Risposta | Prova |
|---|---|---|---|
| A1 | Il progetto parte su questa macchina? | Sì, dopo la correzione di oggi | `import kitchen, bridge` ok; `chef --help` ok; 61 test verdi |
| A2 | Un messaggio dalla console arriva all'Orchestrator DAO? | Arriva in inbox. Viene raccolto solo se qualcuno lancia il ciclo | Prova di oggi; ciclo verificato il 12-13 con modello finto |
| A3 | Un ciclo reale finisce senza errori e senza spesa doppia? | No | G-59, G-60 |
| A4 | Rispondono tutti gli 8 posti? | 7 hanno risposto a maggio; Legal mai provato | Bus |
| A5 | I veti fermano davvero qualcosa? | No | G-64, M3 non iniziato |
| A6 | Una richiesta diventa una pizza? | No | `FEATURE_REQUEST` non esiste; la conversione è in uno script che nessuno avvia |
| A7 | L'inbox regge due lettori? | No | G-19, G-66 |
| A8 | Un bake produce codice vero, provato e misurato? | No | G-10, G-11, G-12, G-68 |
| A9 | Lo stop a 120K token è applicato? Un crash si recupera? | No, no | D-018 non applicato, G-21 |
| A10 | Puoi accettare o rifiutare una pizza? | No | G-41 |
| A11 | Quali pannelli mostrano dati finti o fermi? | Overview (stato di maggio), Usage (99.8% fisso, token a 0), governance e pizzaforge (costanti) | G-42 |
| A12 | CLAUDE.md descrive ciò che gira? | No | G-07 |
| A13 | Il perimetro «solo C-level» tiene? | Sì, lato server | `/api/table`, `/api/messages` e l'invio rifiutano o escludono ciò che sta sotto il tavolo, con test dedicati. Protocol Audit mostra tipi, conteggi e nomi di file, non il testo dei messaggi |

### 3.2 Decisioni tue

In ordine: ogni risposta sblocca il passo successivo. Dove indico una proposta, è quella che seguirei.

**Aggiornamento 31-12:** hai risposto a tutte; le risposte sono le decisioni D-024…D-028 in `.claude/memory/decisions.log` e il piano che ne segue è in `TRACKER.md` §2. La pagina Bake Sim è stata tolta.

| # | Domanda | Proposta | Cosa sblocca |
|---|---|---|---|
| F1 | Posso fare commit del lavoro di oggi (console, D-021, D-022, D-023)? | Sì, in tre commit: backend e test, console, tracker | Mette al sicuro il lavoro |
| F2 | Rimuovi i due launch agent vecchi (F-2)? | Sì | Toglie un errore ogni 300 s |
| F3 | `.codex/` e `AGENTS.md` sono voluti? | Dimmi se tracciarli o ignorarli | `git status` pulito |
| F4 | Chi avvia il ciclo dell'Orchestrator DAO? | Parte da solo all'invio, limitato al messaggio appena scritto; un pulsante «Run cycle» per il resto | Risposte senza terminale |
| F5 | Quanto vuoi spendere per il primo ciclo reale, e a chi scrive il composer se non scegli? | 1 dollaro di tetto; predefinito il solo Orchestrator DAO (circa $0.01), tavolo intero su scelta (circa $0.10) | Primo giro vero |
| F6 | I C-level devono parlarsi tra loro? | Sì, su richiesta: un secondo giro in cui ogni posto legge le risposte degli altri (costo doppio) | Un tavolo vero, non otto monologhi |
| F7 | Chi chiude la decisione del tavolo? | L'Orchestrator DAO scrive sintesi e proposta; tu approvi; solo allora parte `PIZZA_REQUEST` | Il passaggio «decisione presa → Orchestrator Forge» |
| F8 | Veti, avvisi e verifiche passano tutti dai due orchestrator? | Sì, senza eccezioni: CFO, CISO, CRO, Legal e QA Verifier non scrivono più a Maestro, e Maestro non scrive più a loro | Disegno del bridge unico (M1) |
| F9 | La riga di comando `chef` può ancora dare ordini a PizzaForge? | Resta come strumento di sviluppo; la console passa sempre dall'Orchestrator DAO | Chiude G-66 |
| F10 | Archivio i 21 messaggi vecchi e gli 11 task mai chiusi? | Sì, in `inbox/archive/` | Toglie la spesa doppia di G-60 al primo ciclo |
| F11 | Creo il repo `pizza-sandbox`? In che linguaggio? | Sì, Python | M2 |
| F12 | Qual è la fonte di verità dei costi? | Il registro `cost_logs/` scritto dal codice con l'uso reale; la console legge solo quello | Budget, Usage, veto CFO |
| F13 | La pagina Bake Sim (il gioco) resta? | La tolgo dal menu, o la rifaccio come linea temporale sobria | Coerenza con «troppo gamificato» |
| F14 | Nuova data per Beta 1 o taglio di perimetro? | Taglio: Beta 1 = un giro completo su una feature (bridge unico, bake misurato, accetta/rifiuta); governance a regole subito dopo | Piano realistico |
| F15 | Riscrivo CLAUDE.md su ciò che gira davvero? | Sì, sotto i 5K token | Agenti che partono da fatti veri |

### 3.3 Ordine che propongo dopo le tue risposte

1. G-59 e G-60, archivio dei messaggi vecchi (F10), poi il primo ciclo reale su un solo messaggio (F5).
2. Avvio del ciclo dalla console (F4).
3. Bridge unico con la regola dei due orchestrator: `FEATURE_REQUEST`, decisione del tavolo, `PIZZA_REQUEST` (F7, F8).
4. Bake misurato sul repo di cottura (F11), poi la schermata accetta/rifiuta.

---

## 4. Cosa è cambiato oggi nella console

- Perimetro D-021 applicato sul server: `/api/table`, `/api/table/seats/<id>`, `/api/table/decisions`; `/api/comms/send` e `POST /api/messages` rifiutano i destinatari sotto il C-level; `GET /api/messages` (Ops Log) restituisce solo ciò che si dice al tavolo e gli eventi delle pizze.
- Corretto `comms.normalize`: una risposta con `receivers` veniva attribuita al Founder.
- Console ridisegnata (D-022) e Command Web in sfera 3D con i sette flussi; pagina DAO ⇄ Forge con il confronto regola / come è costruito.
- Limiti rimasti: Kitchen, Journal, Missions, Ops Log, Usage, Config e Bake Sim hanno il nuovo stile ma la struttura di prima; il pacchetto JavaScript è un blocco unico da 818 kB.
