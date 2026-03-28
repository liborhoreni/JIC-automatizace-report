# Automatický týdenní report z kalendáře

Každé pondělí v 8:00 ti přijde email s přehledem událostí z tvého Outlook kalendáře, rozdělených na minulý a tento týden. Filtruje jen události, které obsahují tvá klíčová slova. Běží v cloudu — nepotřebuješ zapnutý počítač.

---

## Jak si flow vytvořit od nuly

1. Otevři [make.powerautomate.com](https://make.powerautomate.com) a klikni **Vytvořit** → **Plánovaný cloudový tok**. Zadej název (např. „Týdenní report") a klikni **Přeskočit**.

2. Klikni na blok **Opakování** a nastav: Interval `1`, Frekvence `Týden`, Časové pásmo `(UTC+01:00) Praha`, V tyto dny `Pondělí`, V těchto hodinách `8`, V těchto minutách `0`, Čas zahájení na příští pondělí (např. `2026-03-30T08:00:00Z`).

3. Pod trigger klikni **+** a hledej **Získání událostí**. Vyber **Získání událostí (V4)** z konektoru Office 365 Outlook. Vyber svůj kalendář. Klikni **Zobrazit pokročilé možnosti** a do pole **Dotaz filtru** klikni na **fx** a vlož:
   ```
   concat('start/dateTime ge ''', formatDateTime(addDays(utcNow(), -14), 'yyyy-MM-dd'), ''' and start/dateTime le ''', formatDateTime(addDays(utcNow(), 14), 'yyyy-MM-dd'), '''')
   ```

4. Přidej akci **Inicializovat proměnnou**: Název `minulyTyden`, Typ `Řetězec`, Hodnota nech prázdnou. Přidej druhou: Název `tentoTyden`, Typ `Řetězec`, Hodnota prázdná.

5. Přidej akci **Použít na všechny** (Apply to each). Do pole „Vybrat výstup" vyber výstup z Získání událostí → `body/value`. Všechny další kroky (6–8) přidávej **dovnitř** tohoto cyklu.

6. Uvnitř cyklu přidej **Podmínku**. Klikni na levé pole, přepni na **fx** a vlož tento výraz (uprav klíčová slova podle sebe):
   ```
   or(contains(toLower(items('Použít_na_všechny')?['subject']), 'mentorská hodinka'), contains(toLower(items('Použít_na_všechny')?['subject']), 'úvodní schůzka'), contains(toLower(items('Použít_na_všechny')?['subject']), 'přednáška'), contains(toLower(items('Použít_na_všechny')?['subject']), 'konzultace'), contains(toLower(items('Použít_na_všechny')?['subject']), 'report'), contains(toLower(items('Použít_na_všechny')?['subject']), 'workshop'))
   ```
   Operátor nech **je rovno**. Pravé pole přepni na **fx** a napiš `true`. Prázdný poslední řádek nech být.

   ⚠️ Nepoužívej víc řádků v OR podmínce — Power Automate přidá prázdný řádek, který nejde smazat a propustí všechny události. Proto musí být vše v jednom výrazu.

7. Ve větvi **True** přidej další **Podmínku** (režim A/AND, dva řádky):
   - Levé pole (fx): `formatDateTime(items('Použít_na_všechny')?['start'], 'yyyy-MM-dd')` — operátor **je větší nebo roven** — pravé pole (fx): `formatDateTime(addDays(utcNow(), -7), 'yyyy-MM-dd')`
   - Levé pole (fx): `formatDateTime(items('Použít_na_všechny')?['start'], 'yyyy-MM-dd')` — operátor **je menší než** — pravé pole (fx): `formatDateTime(utcNow(), 'yyyy-MM-dd')`

   Ve větvi **True** přidej **Připojit k proměnné řetězce**: Název `minulyTyden`, Hodnota `• @{items('Použít_na_všechny')?['subject']}<br>`

8. Ve větvi **False** předchozí podmínky přidej další **Podmínku** (AND, dva řádky):
   - Levé pole (fx): `formatDateTime(items('Použít_na_všechny')?['start'], 'yyyy-MM-dd')` — operátor **je větší nebo roven** — pravé pole (fx): `formatDateTime(utcNow(), 'yyyy-MM-dd')`
   - Levé pole (fx): `formatDateTime(items('Použít_na_všechny')?['start'], 'yyyy-MM-dd')` — operátor **je menší než** — pravé pole (fx): `formatDateTime(addDays(utcNow(), 7), 'yyyy-MM-dd')`

   Ve větvi **True** přidej **Připojit k proměnné řetězce**: Název `tentoTyden`, Hodnota `• @{items('Použít_na_všechny')?['subject']}<br>`

9. **Za cyklem** (ne dovnitř!) přidej **Poslat e-mail (V2)** z Office 365 Outlook. Komu: tvůj email. Předmět: `Týdenní report`. V těle emailu klikni na ikonu `</>` (HTML režim) a vlož:
   ```html
   <b>Minulý týden:</b><br>
   @{variables('minulyTyden')}
   <br><b>Tento týden:</b><br>
   @{variables('tentoTyden')}
   ```
   ⚠️ Musíš použít HTML režim (`</>`), jinak se tagy zobrazí jako text.

10. Klikni **Uložit**, pak **Testovat** → **Ručně** → **Spustit tok**. Zkontroluj doručený email.

---

## Dostal/a jsi sdílený flow? Uprav si ho

Pokud ti někdo poslal kopii hotového flow, uprav tyto věci:

1. Při otevření tě Power Automate vyzve k přihlášení — připoj svůj pracovní Outlook (např. `prijmeni@jic.cz`). Pokud ne, klikni v kroku **Získání událostí (V4)** dole na **Změnit připojení**. To samé zkontroluj u kroku **Poslat e-mail (V2)**.

2. V kroku **Získání událostí (V4)** vyber v poli **ID kalendáře** svůj kalendář z rozbalovacího menu.

3. Klikni na **Podmínku** uvnitř cyklu „Použít na všechny". Klikni na levé pole → **fx** a přepiš výraz se svými klíčovými slovy. Formát:
   ```
   or(contains(toLower(items('Použít_na_všechny')?['subject']), 'první slovo'), contains(toLower(items('Použít_na_všechny')?['subject']), 'druhé slovo'), contains(toLower(items('Použít_na_všechny')?['subject']), 'třetí slovo'))
   ```
   Příklady klíčových slov: `schůzka`, `demo`, `nabídka`, `pitch`, `standup`, `retro`, `event`, `kampaň`, `konzultace`, `workshop`, `review`, `kick-off`

4. V kroku **Poslat e-mail (V2)** zkontroluj, že pole **Komu** obsahuje tvůj email.

5. Klikni **Uložit** → **Testovat** → **Ručně** → **Spustit tok**. Zkontroluj email.

---

## Řešení problémů

| Problém | Řešení |
|---|---|
| Email je prázdný | Zkontroluj, že výrazy jsou zadané přes **fx**, ne jako text |
| Projdou všechny události | Přepiš podmínku na jeden `or(contains(...))` výraz (bod 6) |
| HTML tagy viditelné jako text | Klikni na `</>` v editoru těla emailu |
| Chybí některé události | Přidej filtr ±14 dní do Dotazu filtru (bod 3) |
| Flow se nespustí | Zkontroluj, že je flow zapnutý a čas zahájení je správný |

---

## Tipy

- Chceš do reportu dostat nestandardní událost? Přidej do jejího názvu v kalendáři jedno z tvých klíčových slov (např. „report").
- Klíčové slovo přidáš tak, že do výrazu v Podmínce vložíš další `contains(toLower(items('Použít_na_všechny')?['subject']), 'nové slovo')` oddělený čárkou.
- Den a čas odesílání změníš v triggeru Opakování.
