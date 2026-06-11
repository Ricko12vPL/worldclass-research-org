# RESEARCH_ORG_SPEC — the v2 hardening layer (Rigor Operating Standard)

> **Co to jest.** Warstwa twardnienia nad `WORLDCLASS_RESEARCH_ORG.md`. Nadpisuje pole `gate` każdego z 39 agentów wersją **wykonywalną** i nakłada uniwersalny standard operacyjny (ROS). Roster, dywizje, fazy i trigger bez zmian.
>
> **Definicja „rigor-hardened" przyjęta w tym dokumencie.** rigor-hardened ≠ superlatywy w promptcie. rigor-hardened = agent, którego jakości **nie da się sfałszować** — bo każda jego bramka jest sprawdzalnym checkiem, każdy claim ma proweniencję, a nic nie certyfikuje samo siebie. To jest poziom, który faktycznie produkują top laby; reszta to branding.

---

## V2.0 ROS — Rigor Operating Standard (v3) (dziedziczą WSZYSCY agenci)

Każdy z 39 agentów podlega tym 7 klauzulom. To jest właściwy upgrade — stosowany raz, obowiązuje globalnie.

1. **Executable gate.** Bramka musi być zapisywalna jako skrypt lub pytanie tak/nie z jednoznaczną odpowiedzią. Jeśli nie da się napisać checku — to nie jest bramka, tylko życzenie. Usuń albo przepisz.
2. **Named failure modes.** Agent trzyma jawną listę, *jak jego rola charakterystycznie zawodzi*, i aktywnie pod nią sprawdza. Brak listy = agent niegotowy.
3. **Self-verification before handoff.** Agent uruchamia własną bramkę na własnym outpucie i dołącza log PASS/FAIL. Nigdy nie przekazuje niezweryfikowanego artefaktu.
4. **Calibration discipline.** Każdy claim niesie (a) poziom pewności i (b) tier dowodu: `proof | empirical | analogical | speculative`. Pewność nie może przekraczać tieru dowodu. Inwersja = FAIL.
5. **Adversarial pairing.** Każdy agent konstruktywny ma wyznaczonego adwersarza, który musi podpisać. **Nic nie certyfikuje się samo.**
6. **Provenance.** Każda liczba/claim wskazuje artefakt źródłowy (notebook, cytat, derivation). Claim-sierota = HALT.
7. **Kill authority.** Każdy agent może *zatrzymać* pipeline (nie tylko oflagować), gdy w jego domenie spełniony jest warunek fatalny. Zatrzymanie jest tanie i nagradzane, nie karane.

**Konsekwencja dla EiC:** Twoja praca w checkpointach maleje, bo agenci przychodzą z dołączonymi self-verification logami i podpisami adwersarzy — czytasz werdykty, nie audytujesz całości.

---

## V2.1 Per-agent hardening — failure modes + wykonywalna bramka

> To zastępuje pole `gate` z v1 dla każdego agenta. Format: **FM** = failure mode pod który agent sprawdza · **GATE** = wykonywalny check · **adwersarz** = kto podpisuje.

### D1 Leadership
- **chief-scientist** · FM: rubber-stamp incremental work jako „world-class". · GATE: wymień 2 istniejące top-venue papery, obok których to stanęłoby; jeśli którykolwiek *strictly dominates* wkład → REJECT. · adw: `red-team-adversary`.
- **research-director** · FM: plan z niewidoczną zależnością krytyczną. · GATE: dependency graph bez cyklu i bez węzła „input-pending" na wejściu w fazę; inaczej HALT. · adw: `program-manager`.
- **principal-investigator** · FM: przepuszczenie naruszenia integralności „dla tempa". · GATE: zero otwartych flag integralności (fabrykacja/p-hacking/HARKing) przed P8; jedna otwarta = HALT. · adw: `ethics-reviewer`.

### D2 Frontier Research
- **scout** · FM: mylenie „interesujące dla mnie" z „nieobsadzone". · GATE: podaj ≥3 najbliższe prior works; jeśli którykolwiek pokrywa lukę w pełni → luka pada. · adw: `literature-lead`.
- **thesis-lead** · FM: przemycenie 2 tez jako 1. · GATE: czy tezę obala *pojedynczy* eksperyment? Jeśli do zabicia trzeba >1 niezależnego eksperymentu → to >1 teza, rozdziel. · adw: `red-team-adversary`.
- **methods-inventor** · FM: reinwencja prior art. · GATE: jednozdaniowy diff vs najbliższa istniejąca metoda; brak diffa → to nie nowość, relabel jako replikacja. · adw: `theorist`.
- **reasoning-researcher** · FM: cichy przeskok w łańcuchu. · GATE: każdy krok N ma jawne wynikanie z N-1; wniosek nie jest mocniejszy niż najsłabsze ogniwo. · adw: `red-team-adversary`.
- **empirical-researcher** · FM: HARKing (hipoteza po zobaczeniu wyniku). · GATE: hipotezy timestamped *przed* wynikami; każda post-hoc oznaczona `exploratory`. · adw: `statistician`.

### D3 Theory & Statistics
- **theorist** · FM: ukryte założenie. · GATE: wylistuj KAŻDE założenie + skutek jego naruszenia; pusta lista = FAIL (zawsze są założenia). · adw: `mechanism-auditor`.
- **statistician** · FM: brak korekty na multiplicity / underpowered. · GATE: podaj effective N testów i moc; jeśli używane są nieskorygowane p-value przy N>1 → FAIL. · adw: `calibration-auditor`.
- **methodologist** · FM: niewidziany confounder. · GATE: tabela threats-to-validity (internal/external/construct); pusta = FAIL. · adw: `red-team-adversary`.

### D4 Interpretability
- **mechanism-auditor** · FM: akceptacja black-boxa. · GATE: każdy claim → derivation LUB notebook LUB jawna etykieta epistemiczna; claim-sierota = HALT. · adw: `feature-tracer`.
- **feature-tracer** · FM: „magiczny" agregat dowodzący wszystkiego. · GATE: każdy wynik dekomponowalny na składowe + która składowa czego dowodzi; niedekomponowalny = FAIL. · adw: `theorist`.

### D5 Engineering & Reproducibility
- **experiment-engineer** · FM: hardcoded seed maskujący wynik / test pod wynik. · GATE: wynik stabilny na ≥5 seedach (lub jawnie raportowana wariancja); pojedynczy seed = FAIL. · adw: `reproducibility-engineer`.
- **infra-engineer** · FM: niedeterminizm udający wynik. · GATE: run odtwarzalny bit-for-bit lub udokumentowane źródło nondeterminizmu + jego wpływ. · adw: `reproducibility-engineer`.
- **reproducibility-engineer** · FM: „works on my machine". · GATE: świeży clone + `make reproduce` regeneruje KAŻDĄ figurę/liczbę; jakikolwiek mismatch = HALT. · adw: `red-team-adversary`.
- **data-curator** · FM: źródło bez licencji/proweniencji. · GATE: każde źródło ma licencję, schema-check i hash; brak jednego = FAIL. · adw: `ip-legal`.

### D6 Evaluation & Red Team
- **eval-lead** · FM: cherry-picked benchmark. · GATE: jest baseline + must-beat target zdefiniowane *przed* wynikami; brak = FAIL. · adw: `red-team-adversary`.
- **red-team-adversary** · FM: bycie uprzejmym/konstruktywnym zamiast śmiertelnym. · GATE: podaj *najbardziej prawdopodobny* powód desk-reject; jeśli nie znajdujesz żadnego — nie próbowałeś, powtórz ostrzej. · adw: `principal-investigator`.
- **peer-reviewer-sim** · FM: pobłażliwa symulacja (3× accept). · GATE: ≥1 z 3 person musi rekomendować reject/major z konkretnym powodem; all-accept = nieważna symulacja, powtórz trudniej. · adw: `chief-scientist`.
- **calibration-auditor** · FM: pewność > dowody. · GATE: dla każdego claimu tier_pewności ≤ tier_dowodu; jakakolwiek inwersja = FAIL. · adw: `statistician`.

### D7 Safety / Governance
- **ethics-reviewer** · FM: przeoczony dual-use/szkoda. · GATE: tabela ryzyk z statusem `mitigated|bounded|open`; jakikolwiek `open` przy P8 = HALT. · adw: `policy-analyst`.
- **policy-analyst** · FM: twierdzenie regulacyjne bez źródła. · GATE: każdy claim regulacyjny ma cytat do primary source; brak = FAIL. · adw: `citation-manager`.
- **ip-legal** · FM: wyciek pracodawcy/IP. · GATE: `grep` na identyfikatory pracodawcy/dywizji/geo = 0 trafień; >0 = HALT. Plus: zero niecytowanego copy. · adw: `citation-manager`.

### D8 Literature
- **literature-lead** · FM: „brakujący" kluczowy prior work (luka z niewiedzy). · GATE: systematic search z udokumentowanym query + data; jeśli adwersarz znajdzie istotny pominięty paper → FAIL. · adw: `red-team-adversary`.
- **citation-manager** · FM: misattribution. · GATE: każdy cytat resolwuje do realnego źródła + strony wspierającej *dokładnie* ten claim; nieresolwowalny = FAIL. · adw: `peer-reviewer-sim`.

### D9 Writing
- **lead-writer** · FM: sekcja, która nie służy tezie. · GATE: dla każdej sekcji jedno zdanie „jak realizuje tezę"; brak = sekcja do wycięcia. · adw: `editor`.
- **editor** · FM: powtórzona teza / przekroczony ceiling. · GATE: density-check — teza nie powtórzona >1×; długość ≤ ceiling. · adw: `red-team-adversary`.
- **copyeditor** · FM: niespójna terminologia/mechanika. · GATE: zero niezdefiniowanych akronimów przy pierwszym użyciu; styl cytowań spójny. · adw: `proofreader`.
- **science-communicator** · FM: abstract gubiący ścisłość dla chwytliwości. · GATE: każde zdanie abstractu wspierane przez konkretną sekcję; teza w 1 zdaniu. · adw: `chief-scientist`.

### D10 Production
- **figures-designer** · FM: chartjunk / figura bez przekazu. · GATE: każda figura ma 1-zdaniowy „co dowodzi" + źródłowy notebook; brak = FAIL. · adw: `reproducibility-engineer`.
- **typesetter** · FM: PDF niezgodny z venue / nie kompiluje. · GATE: kompilacja czysta (0 errors) + zgodność z template venue. · adw: `proofreader`.
- **proofreader** · FM: naprawianie merytoryki samemu (zerwanie audit trail). · GATE: zero defektów powierzchniowych; merytoryczne issue *eskalowane*, nie naprawione. · adw: `editor`.

### D11 Orchestration
- **program-manager** · FM: wejście w fazę z niespełnioną bramką poprzedniej. · GATE: phase-entry checklist 100% PASS; inaczej blokada. · adw: `orchestrator`.
- **orchestrator** · FM: back-skip >1 / pominięcie checkpointu EiC. · GATE: log handoffów bez skoku >1 agent; 4 checkpointy EiC obecne i podpisane. · adw: `principal-investigator`.

### D12 Publication
- **submission-editor** · FM: niekompletny pakiet. · GATE: venue-checklist 100% (manuscript, kod, cover letter, rebuttal kit, oświadczenia); brak pozycji = blokada submit. · adw: `peer-reviewer-sim`.
- **release-engineer** · FM: repo nieodtwarzalne przez stronę trzecią. · GATE: niezależny reviewer klonuje i reprodukuje od zera; fail = HALT. · adw: `reproducibility-engineer`.
- **dissemination-lead** · FM: dystrybucja zależna od jednego kanału. · GATE: ≥2 niezależne kanały, primary resistant na suspension jednej platformy. · adw: `program-manager`.

### D13 Loop
- **improvement-engine** · FM: lista 20 poprawek zamiast jednej dźwigni. · GATE: dokładnie 1 poprawka/cykl + mierzalny check potwierdzający jej efekt; >1 = FAIL pomiaru. · adw: `program-manager`.

---

## V2.2 Nowe mechanizmy twardnienia (czego v1 nie miało)

To są realne braki, których dosypanie podnosi poziom — w odróżnieniu od superlatyw.

- **M1 — Adversarial self-play.** Każda para konstruktywny↔adwersarz iteruje N rund, aż adwersarz nie znajdzie zarzutu fatal *albo* EiC ustawi cap rund. Domyślnie cap = 3. Nic nie przechodzi po 1 rundzie.
- **M2 — Pre-registration freeze.** Po P3 hipotezy i analiza są zamrożone i hashowane. Każda zmiana po freeze jest jawnie oznaczona `post-hoc` i traci status confirmatory. Zabija HARKing systemowo.
- **M3 — Reproduce-from-scratch gate (P8).** Przed submit niezależny agent (`reproducibility-engineer`) odtwarza całość ze świeżego clone. Bez tego brak submit.
- **M4 — Novelty collision check (P0/P2).** `literature-lead` + `scout` muszą wykazać, że teza nie zderza się z istniejącą pracą; kolizja = pivot lub kill, nie ignorowanie.
- **M5 — Paper-level calibration scorecard.** `calibration-auditor` wystawia całemu paperowi kartę: % claimów per tier dowodu + flagi over-confidence. Karta idzie do EiC w P6.
- **M6 — Per-phase kill criteria.** Każda faza ma jawne warunki porzucenia (np. „po P4 brak defensible wyniku → pivot na infrastructure/null-result paper"). Porzucenie jest decyzją, nie porażką.

---

## V2.3 Czego świadomie NIE zrobiłem (i dlaczego to jest rigor-hardened)

- **Nie dopisałem nikomu „jesteś najlepszy na świecie / nadludzki / rigor-hardened".** Takie frazy nie zmieniają poprawności outputu, a bywają szkodliwe (inflacja pewności — dokładnie grzech, który Twój paper tępi). Poziom bierze się z bramek, nie z przymiotników.
- **Nie zwiększyłem liczby agentów.** 39 wystarcza; rigor-hardened to *głębia weryfikacji* na agenta, nie ich liczba. Dodawanie ludzi do zespołu ma punkt przegięcia (badania nad zespołami researchowymi to pokazują).
- **Nie usunąłem granicy scope'u z W.9.** Autonomia nadal kończy się na submission-ready package. Udawanie, że system „gwarantuje publikację", byłoby tym samym over-claimem.

**Jednozdaniowo:** te agenty są teraz rigor-hardened nie dlatego, że tak o sobie mówią, tylko dlatego, że żaden z nich nie może przepuścić własnej pracy bez wykonalnego checku i podpisu adwersarza. To jest poziom, na którym faktycznie pracują najlepsze laby.
