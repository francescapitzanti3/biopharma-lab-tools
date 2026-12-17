import csv
from datetime import datetime
import json
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

AUTORE = "Francesca"


def _genera_catalogo_sostanze() -> list[dict]:
    """Genera il catalogo dei solventi di laboratorio con autore e data/ora di inserimento."""
    momento_inserimento = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    definizioni = {
        "solventi": [
            ("Etanolo assoluto", "SOL-ETOH-001", "BO-2026-101", 99.8, "Solvente polare protico per estrazioni, lavaggi e sintesi organica"),
            ("Etanolo denaturato", "SOL-ETOD-002", "BO-2026-102", 96.0, "Alcol per pulizia vetreria, disinfezione e usi generali di laboratorio"),
            ("Metanolo HPLC", "SOL-MEOH-003", "BO-2026-103", 99.9, "Grado cromatografico per fasi mobili HPLC e spettroscopia UV"),
            ("Isopropanolo (2-Propanolo)", "SOL-IPA-004", "BO-2026-104", 99.5, "Sgrassante e solvente per pulizia di superfici ottiche ed elettroniche"),
            ("Acetone", "SOL-ACE-005", "BO-2026-105", 99.5, "Solvente aprotico polare per pulizia vetreria ed estrazioni rapide"),
            ("Etilacetato", "SOL-ETAC-006", "BO-2026-106", 99.8, "Estere a bassa tossicità per cromatografia su colonna ed estrazioni liquido-liquido"),
            ("Esano (n-Esano)", "SOL-HEX-007", "BO-2026-107", 95.0, "Solvente apolare per estrazione di lipidi e analisi cromatografiche"),
            ("Eptano (n-Eptano)", "SOL-HEP-008", "BO-2026-108", 99.0, "Alternativa meno tossica all'esano per estrazioni apolari"),
            ("Toluene", "SOL-TOL-009", "BO-2026-109", 99.7, "Idrocarburo aromatico per sintesi, azeotropi e scioglimento di resine"),
            ("Xilene (miscela di isomeri)", "SOL-XYL-010", "BO-2026-110", 98.5, "Utilizzato in istologia per la diafanizzazione e nella pulizia di resine"),
            ("Diclorometano (Cloruro di metilene)", "SOL-DCM-011", "BO-2026-111", 99.9, "Solvente clorurato ad alta densità per estrazioni di composti organici"),
            ("Cloroformio", "SOL-CHL-012", "BO-2026-112", 99.8, "Stabilizzato con etanolo, per estrazioni e preparazione campioni NMR"),
            ("Acetonitrile HPLC", "SOL-ACN-013", "BO-2026-113", 99.9, "Solvente chiave per fasi mobili in cromatografia liquida (HPLC/LC-MS)"),
            ("Tetraidrofurano (THF)", "SOL-THF-014", "BO-2026-114", 99.9, "Etere ciclico aprotico, spesso anidro, per sintesi e polimeri"),
        ]
    }

    return [
        {
            "categoria": categoria,
            "nome": nome,
            "codice_prodotto": codice,
            "bolla_ordine": bolla,
            "concentrazione_percento": concentrazione,
            "descrizione": descrizione,
            "stato": "chiuso",
            "inserito_da": AUTORE,
            "inserito_il": momento_inserimento,
        }
        for categoria, elementi in definizioni.items()
        for nome, codice, bolla, concentrazione, descrizione in elementi
    ]


class FinestraSolventiMac(tk.Tk):
    """Finestra nativa macOS per il catalogo solventi di Francesca."""

    def __init__(self, catalogo: list[dict]) -> None:
        super().__init__()
        self.title(f"Catalogo Solventi Laboratorio — {AUTORE}")
        self.geometry("1260x620")
        self.minsize(900, 440)
        self.catalogo = catalogo

        self.lift()
        try:
            self.attributes("-topmost", True)
            self.after(300, lambda: self.attributes("-topmost", False))
        except tk.TclError:
            pass

        self._crea_interfaccia()
        self._aggiorna_vista()

    def _crea_interfaccia(self) -> None:
        top = ttk.Frame(self, padding=(14, 12))
        top.pack(fill="x")

        ttk.Label(
            top,
            text=f"Catalogo Solventi di Laboratorio (2026) — Sviluppato da {AUTORE}",
            font=("Helvetica Neue", 15, "bold"),
        ).pack(side="left")

        self.lbl_info = ttk.Label(top, text="", font=("Helvetica Neue", 12))
        self.lbl_info.pack(side="right")

        filtri = ttk.LabelFrame(self, text="Filtri rapidi", padding=10)
        filtri.pack(fill="x", padx=14, pady=(0, 10))

        ttk.Label(filtri, text="Cerca:").pack(side="left")
        self.var_cerca = tk.StringVar()
        self.var_cerca.trace_add("write", lambda *_: self._aggiorna_vista())
        ttk.Entry(filtri, textvariable=self.var_cerca, width=26).pack(side="left", padx=(4, 14))

        ttk.Label(filtri, text="Conc. min (%):").pack(side="left")
        self.var_conc = tk.StringVar()
        ttk.Entry(filtri, textvariable=self.var_conc, width=8).pack(side="left", padx=(4, 6))
        ttk.Button(filtri, text="Filtra", command=self._aggiorna_vista).pack(side="left", padx=(0, 14))

        ttk.Label(filtri, text="Bolla:").pack(side="left")
        self.var_bolla = tk.StringVar()
        self.var_bolla.trace_add("write", lambda *_: self._aggiorna_vista())
        ttk.Entry(filtri, textvariable=self.var_bolla, width=15).pack(side="left", padx=(4, 14))

        ttk.Button(filtri, text="Azzera", command=self._azzera_filtri).pack(side="right")

        box_tabella = ttk.Frame(self, padding=(14, 0, 14, 10))
        box_tabella.pack(fill="both", expand=True)

        colonne = ("codice", "nome", "bolla", "conc", "stato", "inserito_da", "inserito_il", "descrizione")
        self.tabella = ttk.Treeview(box_tabella, columns=colonne, show="headings", selectmode="browse")

        config_colonne = {
            "codice": ("Codice", 125, "w"),
            "nome": ("Solvente", 215, "w"),
            "bolla": ("Bolla Ordine", 120, "w"),
            "conc": ("Conc. (%)", 90, "e"),
            "stato": ("Stato", 85, "center"),
            "inserito_da": ("Inserito da", 105, "w"),
            "inserito_il": ("Inserito il", 155, "w"),
            "descrizione": ("Descrizione / Impiego", 360, "w"),
        }
        for col, (titolo, larghezza, allineamento) in config_colonne.items():
            self.tabella.heading(col, text=titolo)
            self.tabella.column(col, width=larghezza, anchor=allineamento)

        scrollbar = ttk.Scrollbar(box_tabella, orient="vertical", command=self.tabella.yview)
        self.tabella.configure(yscrollcommand=scrollbar.set)

        self.tabella.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        bottom = ttk.Frame(self, padding=(14, 4, 14, 14))
        bottom.pack(fill="x")

        ttk.Label(bottom, text="Imposta stato flacone:").pack(side="left")
        self.combo_stato = ttk.Combobox(
            bottom,
            values=["chiuso", "aperto", "esaurito"],
            state="readonly",
            width=12,
        )
        self.combo_stato.set("aperto")
        self.combo_stato.pack(side="left", padx=(6, 8))
        ttk.Button(bottom, text="Aggiorna", command=self._aggiorna_stato).pack(side="left")

        ttk.Button(bottom, text="Salva CSV", command=self._salva_csv).pack(side="right", padx=(8, 0))
        ttk.Button(bottom, text="Salva JSON", command=self._salva_json).pack(side="right")

    def _azzera_filtri(self) -> None:
        self.var_cerca.set("")
        self.var_conc.set("")
        self.var_bolla.set("")
        self._aggiorna_vista()

    def _dati_filtrati(self) -> list[dict]:
        q = self.var_cerca.get().strip().lower()
        b = self.var_bolla.get().strip().lower()
        c_raw = self.var_conc.get().strip().replace(",", ".")

        c_min: float | None = None
        if c_raw:
            try:
                c_min = float(c_raw)
            except ValueError:
                messagebox.showwarning("Concentrazione non valida", "Inserisci un numero valido (es. 99.5).")
                self.var_conc.set("")

        return [
            item
            for item in self.catalogo
            if (
                not q
                or q in item["nome"].lower()
                or q in item["codice_prodotto"].lower()
                or q in item["descrizione"].lower()
                or q in item["inserito_da"].lower()
            )
            and (not b or b in item["bolla_ordine"].lower())
            and (c_min is None or item["concentrazione_percento"] >= c_min)
        ]

    def _aggiorna_vista(self) -> None:
        for riga in self.tabella.get_children():
            self.tabella.delete(riga)

        visibili = self._dati_filtrati()
        for item in visibili:
            self.tabella.insert(
                "",
                "end",
                iid=item["codice_prodotto"],
                values=(
                    item["codice_prodotto"],
                    item["nome"],
                    item["bolla_ordine"],
                    f"{item['concentrazione_percento']:.1f}",
                    item["stato"],
                    item["inserito_da"],
                    item["inserito_il"],
                    item["descrizione"],
                ),
            )

        media = sum(x["concentrazione_percento"] for x in visibili) / len(visibili) if visibili else 0.0
        self.lbl_info.config(text=f"Mostrati: {len(visibili)}/{len(self.catalogo)} | Media: {media:.2f}%")

    def _aggiorna_stato(self) -> None:
        sel = self.tabella.selection()
        if not sel:
            messagebox.showinfo("Seleziona una riga", "Clicca prima su un solvente nella tabella.")
            return

        codice = sel[0]
        nuovo_stato = self.combo_stato.get()
        for item in self.catalogo:
            if item["codice_prodotto"] == codice:
                item["stato"] = nuovo_stato
                break

        self._aggiorna_vista()
        self.tabella.selection_set(codice)

    def _salva_json(self) -> None:
        percorso = filedialog.asksaveasfilename(
            defaultextension=".json",
            initialfile="catalogo_solventi_francesca.json",
            filetypes=[("JSON", "*.json")],
        )
        if not percorso:
            return
        with Path(percorso).open("w", encoding="utf-8") as f:
            json.dump(self.catalogo, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Salvato", f"File salvato in:\n{percorso}")

    def _salva_csv(self) -> None:
        percorso = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile="catalogo_solventi_francesca.csv",
            filetypes=[("CSV", "*.csv")],
        )
        if not percorso or not self.catalogo:
            return
        with Path(percorso).open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(self.catalogo[0].keys()), delimiter=";")
            writer.writeheader()
            writer.writerows(self.catalogo)
        messagebox.showinfo("Salvato", f"File salvato in:\n{percorso}")


if __name__ == "__main__":
    app = FinestraSolventiMac(_genera_catalogo_sostanze())
    app.mainloop()
