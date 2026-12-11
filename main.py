import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import tarefas


FONTE = "Segoe UI"
DICA = "Dica: dê um duplo clique em uma tarefa para editá-la."

# ======================================
# PALETAS DE CORES
# ======================================

TEMA_CLARO = {
    "fundo": "#f4f6fb", "painel": "#ffffff", "zebra": "#f7f8fd",
    "texto": "#1f2937", "sub": "#6b7280", "entrada": "#ffffff",
    "borda": "#e2e6ef", "botao": "#eceff6", "hover": "#dde2ee",
    "destaque": "#4f46e5", "destaque_hover": "#4338ca",
    "selecao": "#dfe3ff", "selecao_texto": "#1e1b4b",
    "ok": "#16a34a", "erro": "#dc2626"
}

TEMA_ESCURO = {
    "fundo": "#12131a", "painel": "#1c1e2b", "zebra": "#212334",
    "texto": "#e5e7eb", "sub": "#9ca3af", "entrada": "#262938",
    "borda": "#2f3245", "botao": "#2a2d3e", "hover": "#363a50",
    "destaque": "#6366f1", "destaque_hover": "#818cf8",
    "selecao": "#3b3f78", "selecao_texto": "#ffffff",
    "ok": "#4ade80", "erro": "#f87171"
}

# Cor de cada cartão de estatística
CORES_STATS = {
    "total": "#6366f1", "pendentes": "#f59e0b",
    "concluidas": "#22c55e", "atrasadas": "#ef4444"
}

ICONE_PRIORIDADE = {"Alta": "▲ Alta", "Média": "● Média", "Baixa": "▼ Baixa"}


class GerenciadorTarefas:

    def __init__(self, janela):
        self.janela = janela
        self.tema_escuro = False
        self.tabela = None
        self.cartoes = {}
        self.combos = []
        self.id_aviso = None

        self.janela.title("Gerenciador de Tarefas")
        self.ajustar_janela()

        self.configurar_estilo()
        self.aplicar_tema()
        self.criar_interface()
        self.aplicar_tema()  # recolore os widgets criados agora
        self.atualizar_tabela()

    def ajustar_janela(self):
        # O tamanho da janela se adapta ao tamanho da tela
        largura = min(1200, self.janela.winfo_screenwidth() - 40)
        altura = min(860, self.janela.winfo_screenheight() - 100)

        self.janela.geometry(f"{largura}x{altura}+10+10")
        self.janela.minsize(min(980, largura), min(680, altura))

    # ======================================
    # TEMA
    # ======================================

    def configurar_estilo(self):
        self.estilo = ttk.Style()
        self.estilo.theme_use("clam")

        # Remove a borda padrão da tabela
        self.estilo.layout(
            "Treeview", [("Treeview.treearea", {"sticky": "nswe"})]
        )

    def estilizar_botao(self, nome, bg, hover, fg="#ffffff",
                        fonte=(FONTE, 10), padding=(14, 8)):
        e = self.estilo
        e.configure(
            nome, background=bg, foreground=fg, bordercolor=bg,
            lightcolor=bg, darkcolor=bg, focuscolor=bg,
            borderwidth=0, relief="flat", font=fonte, padding=padding
        )
        estados = [("pressed", hover), ("active", hover)]
        e.map(
            nome, background=estados, bordercolor=estados,
            lightcolor=estados, darkcolor=estados,
            foreground=[("active", fg)]
        )

    def aplicar_tema(self):

        c = TEMA_ESCURO if self.tema_escuro else TEMA_CLARO
        self.cores = c
        e = self.estilo

        self.janela.configure(bg=c["fundo"])

        # Base
        e.configure(
            ".", font=(FONTE, 10), background=c["fundo"],
            foreground=c["texto"], bordercolor=c["borda"]
        )
        e.configure("TFrame", background=c["fundo"])
        e.configure(
            "Card.TFrame", background=c["painel"], relief="solid",
            borderwidth=1, bordercolor=c["borda"],
            lightcolor=c["borda"], darkcolor=c["borda"]
        )
        e.configure("Plain.TFrame", background=c["painel"])

        # Textos
        e.configure("TLabel", background=c["fundo"], foreground=c["texto"])
        e.configure("Titulo.TLabel", font=(FONTE, 22, "bold"))
        e.configure("Sub.TLabel", foreground=c["sub"])
        e.configure("Card.TLabel", background=c["painel"])
        e.configure(
            "CardTitle.TLabel", background=c["painel"],
            font=(FONTE, 11, "bold")
        )
        e.configure(
            "CardSub.TLabel", background=c["painel"], foreground=c["sub"]
        )

        # Botões
        self.estilizar_botao("TButton", c["botao"], c["hover"], c["texto"])
        self.estilizar_botao(
            "Primary.TButton", c["destaque"], c["destaque_hover"],
            fonte=(FONTE, 10, "bold")
        )
        for nome, cor, cor_ativa in [
            ("Concluir", "#16a34a", "#15803d"),
            ("Reabrir", "#2563eb", "#1d4ed8"),
            ("Editar", "#d97706", "#b45309"),
            ("Excluir", "#dc2626", "#b91c1c")
        ]:
            self.estilizar_botao(
                f"{nome}.TButton", cor, cor_ativa,
                fonte=(FONTE, 11, "bold"), padding=12
            )

        # Campos de texto
        foco = [("focus", c["destaque"])]
        e.configure(
            "TEntry", fieldbackground=c["entrada"], foreground=c["texto"],
            insertcolor=c["texto"], bordercolor=c["borda"],
            lightcolor=c["borda"], darkcolor=c["borda"], padding=6
        )
        e.map(
            "TEntry", bordercolor=foco, lightcolor=foco, darkcolor=foco
        )

        e.configure(
            "TCombobox", fieldbackground=c["entrada"],
            background=c["botao"], foreground=c["texto"],
            arrowcolor=c["texto"], bordercolor=c["borda"],
            lightcolor=c["borda"], darkcolor=c["borda"], padding=5
        )
        e.map(
            "TCombobox",
            fieldbackground=[("readonly", c["entrada"])],
            foreground=[("readonly", c["texto"])],
            selectbackground=[("readonly", c["entrada"])],
            selectforeground=[("readonly", c["texto"])],
            background=[("active", c["hover"])],
            bordercolor=foco, lightcolor=foco, darkcolor=foco
        )

        # Lista suspensa dos comboboxes
        self.janela.option_add("*TCombobox*Listbox.font", (FONTE, 10))
        self.janela.option_add("*TCombobox*Listbox.background", c["entrada"])
        self.janela.option_add("*TCombobox*Listbox.foreground", c["texto"])
        self.janela.option_add(
            "*TCombobox*Listbox.selectBackground", c["selecao"]
        )
        self.janela.option_add(
            "*TCombobox*Listbox.selectForeground", c["selecao_texto"]
        )
        for combo in self.combos:
            try:
                self.janela.tk.eval(
                    f"[ttk::combobox::PopdownWindow {combo}].f.l configure"
                    f" -background {c['entrada']} -foreground {c['texto']}"
                    f" -selectbackground {c['selecao']}"
                    f" -selectforeground {c['selecao_texto']}"
                )
            except tk.TclError:
                pass

        # Tabela
        e.configure(
            "Treeview", rowheight=36, font=(FONTE, 10),
            background=c["painel"], fieldbackground=c["painel"],
            foreground=c["texto"], borderwidth=0
        )
        e.map(
            "Treeview",
            background=[("selected", c["selecao"])],
            foreground=[("selected", c["selecao_texto"])]
        )
        e.configure(
            "Treeview.Heading", font=(FONTE, 10, "bold"), padding=10,
            background=c["botao"], foreground=c["texto"], relief="flat",
            bordercolor=c["borda"], lightcolor=c["botao"],
            darkcolor=c["botao"]
        )
        e.map("Treeview.Heading", background=[("active", c["hover"])])

        e.configure(
            "Vertical.TScrollbar", background=c["botao"],
            troughcolor=c["painel"], bordercolor=c["painel"],
            arrowcolor=c["texto"], lightcolor=c["botao"],
            darkcolor=c["botao"]
        )
        e.map("Vertical.TScrollbar", background=[("active", c["hover"])])

        # Barra de progresso
        verde = CORES_STATS["concluidas"]
        e.configure(
            "Prog.Horizontal.TProgressbar", troughcolor=c["borda"],
            background=verde, bordercolor=c["borda"],
            lightcolor=verde, darkcolor=verde, thickness=10
        )

        # Cartões de estatísticas (widgets tk comuns)
        for chave, w in self.cartoes.items():
            w["quadro"].config(bg=c["painel"], highlightbackground=c["borda"])
            w["barra"].config(bg=CORES_STATS[chave])
            w["valor"].config(bg=c["painel"], fg=CORES_STATS[chave])
            w["titulo"].config(bg=c["painel"], fg=c["sub"])

        # Cores das linhas da tabela
        if self.tabela is not None:
            self.tabela.tag_configure("par", background=c["painel"])
            self.tabela.tag_configure("impar", background=c["zebra"])
            self.tabela.tag_configure("concluida", foreground=c["ok"])
            self.tabela.tag_configure("atrasada", foreground=c["erro"])

    def atualizar_tema(self):

        self.tema_escuro = not self.tema_escuro
        self.aplicar_tema()
        self.limpar_aviso()

        self.botao_tema.config(
            text="☀ Modo claro" if self.tema_escuro else "🌙 Modo escuro"
        )

    # ======================================
    # AVISOS (substituem os pop-ups de sucesso)
    # ======================================

    def mostrar_aviso(self, texto):

        if self.id_aviso:
            self.janela.after_cancel(self.id_aviso)

        self.label_aviso.config(
            text=f"✔  {texto}", foreground=self.cores["ok"]
        )
        self.id_aviso = self.janela.after(4000, self.limpar_aviso)

    def limpar_aviso(self):

        if self.id_aviso:
            self.janela.after_cancel(self.id_aviso)
            self.id_aviso = None

        self.label_aviso.config(text=DICA, foreground="")

    # ======================================
    # INTERFACE
    # ======================================

    def criar_card(self, titulo, **pack_opcoes):
        """Cria um cartão branco com título e devolve o frame."""

        card = ttk.Frame(self.janela, style="Card.TFrame", padding=14)
        card.pack(**pack_opcoes)
        ttk.Label(card, text=titulo, style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=10, sticky="w", pady=(0, 8)
        )
        return card

    def criar_interface(self):

        # CABEÇALHO

        cabecalho = ttk.Frame(self.janela)
        cabecalho.pack(fill="x", padx=25, pady=(18, 8))

        bloco = ttk.Frame(cabecalho)
        bloco.pack(side="left")

        ttk.Label(
            bloco, text="Gerenciador de Tarefas", style="Titulo.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            bloco,
            text=f"Hoje, {date.today().strftime('%d/%m/%Y')}  ·  "
                 "organize suas tarefas e prazos",
            style="Sub.TLabel"
        ).pack(anchor="w")

        self.botao_tema = ttk.Button(
            cabecalho, text="🌙 Modo escuro", command=self.atualizar_tema
        )
        self.botao_tema.pack(side="right")

        # ESTATÍSTICAS

        frame_stats = ttk.Frame(self.janela)
        frame_stats.pack(fill="x", padx=20, pady=6)

        for chave, titulo in [
            ("total", "Total de tarefas"),
            ("pendentes", "Pendentes"),
            ("concluidas", "Concluídas"),
            ("atrasadas", "Atrasadas")
        ]:
            quadro = tk.Frame(frame_stats, highlightthickness=1, bd=0)
            quadro.pack(side="left", fill="both", expand=True, padx=5)

            barra = tk.Frame(quadro, width=5)
            barra.pack(side="left", fill="y")

            valor = tk.Label(
                quadro, text="0", font=(FONTE, 24, "bold"), anchor="w"
            )
            valor.pack(anchor="w", padx=14, pady=(8, 0))

            rotulo = tk.Label(
                quadro, text=titulo, font=(FONTE, 10), anchor="w"
            )
            rotulo.pack(anchor="w", padx=14, pady=(0, 8))

            self.cartoes[chave] = {
                "quadro": quadro, "barra": barra,
                "valor": valor, "titulo": rotulo
            }

        # PROGRESSO GERAL

        frame_prog = ttk.Frame(self.janela)
        frame_prog.pack(fill="x", padx=25, pady=(8, 2))

        self.label_progresso = ttk.Label(
            frame_prog, text="Progresso geral: 0%", style="Sub.TLabel"
        )
        self.label_progresso.pack(anchor="w")

        self.barra_progresso = ttk.Progressbar(
            frame_prog, style="Prog.Horizontal.TProgressbar",
            maximum=100, mode="determinate"
        )
        self.barra_progresso.pack(fill="x", pady=(4, 0))

        # CADASTRO

        cadastro = self.criar_card(
            "Nova tarefa", fill="x", padx=25, pady=8
        )

        ttk.Label(cadastro, text="Descrição", style="CardSub.TLabel").grid(
            row=1, column=0, sticky="w", padx=6
        )
        ttk.Label(cadastro, text="Prioridade", style="CardSub.TLabel").grid(
            row=1, column=1, sticky="w", padx=6
        )
        ttk.Label(
            cadastro, text="Prazo (DD/MM/AAAA)", style="CardSub.TLabel"
        ).grid(row=1, column=2, sticky="w", padx=6)

        self.entrada_descricao = ttk.Entry(cadastro, font=(FONTE, 11))
        self.entrada_descricao.grid(row=2, column=0, sticky="ew", padx=6)

        self.combo_prioridade = ttk.Combobox(
            cadastro, values=tarefas.PRIORIDADES,
            state="readonly", width=10, font=(FONTE, 10)
        )
        self.combo_prioridade.set("Média")
        self.combo_prioridade.grid(row=2, column=1, padx=6)
        self.combos.append(self.combo_prioridade)

        self.entrada_prazo = ttk.Entry(cadastro, width=14, font=(FONTE, 11))
        self.entrada_prazo.grid(row=2, column=2, padx=6)

        ttk.Button(
            cadastro, text="＋  Adicionar tarefa", command=self.adicionar,
            style="Primary.TButton", cursor="hand2"
        ).grid(row=2, column=3, padx=6)

        cadastro.columnconfigure(0, weight=1)

        self.entrada_descricao.bind("<Return>", lambda e: self.adicionar())
        self.entrada_prazo.bind("<Return>", lambda e: self.adicionar())

        # PESQUISA E FILTROS

        filtros = self.criar_card(
            "Pesquisar e filtrar", fill="x", padx=25, pady=6
        )

        ttk.Label(filtros, text="🔍  Pesquisar", style="CardSub.TLabel").grid(
            row=1, column=0, sticky="w", padx=6
        )
        ttk.Label(filtros, text="Status", style="CardSub.TLabel").grid(
            row=1, column=1, sticky="w", padx=6
        )
        ttk.Label(filtros, text="Prioridade", style="CardSub.TLabel").grid(
            row=1, column=2, sticky="w", padx=6
        )

        self.entrada_pesquisa = ttk.Entry(filtros, font=(FONTE, 11))
        self.entrada_pesquisa.grid(row=2, column=0, sticky="ew", padx=6)
        self.entrada_pesquisa.bind(
            "<KeyRelease>", lambda e: self.atualizar_tabela()
        )

        self.filtro_status = ttk.Combobox(
            filtros,
            values=["Todas", "Pendentes", "Concluídas", "Atrasadas"],
            state="readonly", width=12, font=(FONTE, 10)
        )
        self.filtro_status.set("Todas")
        self.filtro_status.grid(row=2, column=1, padx=6)

        self.filtro_prioridade = ttk.Combobox(
            filtros, values=["Todas"] + tarefas.PRIORIDADES,
            state="readonly", width=10, font=(FONTE, 10)
        )
        self.filtro_prioridade.set("Todas")
        self.filtro_prioridade.grid(row=2, column=2, padx=6)

        for combo in (self.filtro_status, self.filtro_prioridade):
            combo.bind(
                "<<ComboboxSelected>>", lambda e: self.atualizar_tabela()
            )
            self.combos.append(combo)

        ttk.Button(
            filtros, text="Limpar filtros", command=self.limpar_filtros,
            cursor="hand2"
        ).grid(row=2, column=3, padx=6)

        filtros.columnconfigure(0, weight=1)

        # BARRA DE STATUS (rodapé)
        # IMPORTANTE: tudo que fica no rodapé é posicionado ANTES da
        # tabela, para que o espaço dos botões fique sempre reservado.

        barra_status = ttk.Frame(self.janela)
        barra_status.pack(side="bottom", fill="x", padx=25, pady=(0, 10))

        self.label_aviso = ttk.Label(
            barra_status, text=DICA, style="Sub.TLabel"
        )
        self.label_aviso.pack(anchor="w")

        # ÁREA DE AÇÕES

        frame_acoes = ttk.Frame(self.janela, style="Card.TFrame", padding=14)
        frame_acoes.pack(side="bottom", fill="x", padx=25, pady=(6, 8))

        ttk.Label(
            frame_acoes, text="Ações da tarefa selecionada",
            style="CardTitle.TLabel"
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        botoes = [
            ("✓  CONCLUIR", "Concluir", self.concluir),
            ("↩  REABRIR", "Reabrir", self.reabrir),
            ("✎  EDITAR", "Editar", self.editar),
            ("✗  EXCLUIR", "Excluir", self.excluir)
        ]

        for coluna, (texto, estilo, comando) in enumerate(botoes):
            ttk.Button(
                frame_acoes, text=texto, command=comando,
                style=f"{estilo}.TButton", cursor="hand2"
            ).grid(row=1, column=coluna, sticky="ew", padx=5)

            # Os quatro botões dividem a largura igualmente
            frame_acoes.columnconfigure(coluna, weight=1, uniform="acoes")

        # LISTA DE TAREFAS
        # Ocupa apenas o espaço que sobrar.

        card_tabela = ttk.Frame(
            self.janela, style="Card.TFrame", padding=14
        )
        card_tabela.pack(fill="both", expand=True, padx=25, pady=6)

        ttk.Label(
            card_tabela, text="Lista de tarefas", style="CardTitle.TLabel"
        ).pack(anchor="w", pady=(0, 8))

        frame_tabela = ttk.Frame(card_tabela, style="Plain.TFrame")
        frame_tabela.pack(fill="both", expand=True)

        colunas = ("descricao", "prioridade", "status", "data", "prazo")

        self.tabela = ttk.Treeview(
            frame_tabela, columns=colunas, show="headings",
            selectmode="browse", height=3
        )

        for coluna, titulo, largura in [
            ("descricao", "Descrição da tarefa", 400),
            ("prioridade", "Prioridade", 110),
            ("status", "Status", 120),
            ("data", "Data de criação", 130),
            ("prazo", "Prazo", 120)
        ]:
            self.tabela.heading(coluna, text=titulo)
            self.tabela.column(
                coluna, width=largura, minwidth=80,
                anchor="w" if coluna == "descricao" else "center"
            )

        barra = ttk.Scrollbar(
            frame_tabela, orient="vertical", command=self.tabela.yview
        )
        self.tabela.configure(yscrollcommand=barra.set)

        barra.pack(side="right", fill="y")
        self.tabela.pack(side="left", fill="both", expand=True)

        # Mensagem exibida quando não há nenhuma tarefa para mostrar
        self.label_vazio = ttk.Label(
            frame_tabela, text="", style="CardSub.TLabel",
            font=(FONTE, 11)
        )

        self.tabela.bind("<Double-1>", self.duplo_clique)
        self.tabela.bind("<Delete>", lambda e: self.excluir())

    def duplo_clique(self, evento):
        if self.tabela.identify_row(evento.y):
            self.editar()

    # ======================================
    # AÇÕES
    # ======================================

    def adicionar(self):

        try:
            tarefas.adicionar_tarefa(
                self.entrada_descricao.get(),
                self.combo_prioridade.get(),
                self.entrada_prazo.get()
            )
        except (ValueError, OSError) as erro:
            messagebox.showerror("Erro", str(erro))
            return

        self.entrada_descricao.delete(0, tk.END)
        self.entrada_prazo.delete(0, tk.END)
        self.atualizar_tabela()
        self.mostrar_aviso("Tarefa adicionada com sucesso!")
        self.entrada_descricao.focus_set()

    def limpar_filtros(self):

        self.entrada_pesquisa.delete(0, tk.END)
        self.filtro_status.set("Todas")
        self.filtro_prioridade.set("Todas")
        self.atualizar_tabela()

    def atualizar_tabela(self):

        selecionados = self.tabela.selection()
        self.tabela.delete(*self.tabela.get_children())

        try:
            lista = tarefas.carregar_tarefas()
            estatisticas = tarefas.calcular_estatisticas()
        except (ValueError, OSError) as erro:
            messagebox.showerror("Erro", str(erro))
            return

        pesquisa = self.entrada_pesquisa.get().strip().lower()
        filtro_status = self.filtro_status.get()
        filtro_prioridade = self.filtro_prioridade.get()

        linha = 0

        for tarefa in lista:

            descricao = str(tarefa.get("descricao", ""))
            prioridade = tarefa.get("prioridade", "Média")
            concluida = tarefa.get("concluida", False)
            atrasada = tarefas.esta_atrasada(tarefa)

            if pesquisa and pesquisa not in descricao.lower():
                continue
            if filtro_prioridade not in ("Todas", prioridade):
                continue
            if filtro_status == "Pendentes" and concluida:
                continue
            if filtro_status == "Concluídas" and not concluida:
                continue
            if filtro_status == "Atrasadas" and not atrasada:
                continue

            if concluida:
                status, extra = "✔ Concluída", "concluida"
            elif atrasada:
                status, extra = "⚠ Atrasada", "atrasada"
            else:
                status, extra = "○ Pendente", ""

            # Linhas alternadas (zebra) + cor do status
            tags = ("impar" if linha % 2 else "par",)
            if extra:
                tags += (extra,)

            self.tabela.insert(
                "", "end", iid=tarefa["id"], tags=tags,
                values=(
                    descricao,
                    ICONE_PRIORIDADE.get(prioridade, prioridade),
                    status,
                    tarefas.formatar_data(tarefa.get("data_criacao", "")),
                    tarefas.formatar_data(tarefa.get("prazo", ""))
                    or "Sem prazo"
                )
            )
            linha += 1

        # Mensagem de lista vazia
        if linha == 0:
            self.label_vazio.config(
                text="Nenhuma tarefa cadastrada ainda." if not lista
                else "Nenhuma tarefa encontrada com esses filtros."
            )
            self.label_vazio.place(relx=0.5, rely=0.5, anchor="center")
        else:
            self.label_vazio.place_forget()

        # Mantém a tarefa selecionada depois de atualizar
        for item in selecionados:
            if self.tabela.exists(item):
                self.tabela.selection_set(item)
                self.tabela.focus(item)

        for chave, valor in estatisticas.items():
            self.cartoes[chave]["valor"].config(text=str(valor))

        # Progresso geral
        total = estatisticas["total"]
        pct = round(estatisticas["concluidas"] * 100 / total) if total else 0
        self.barra_progresso["value"] = pct
        self.label_progresso.config(
            text=f"Progresso geral: {pct}% concluído "
                 f"({estatisticas['concluidas']} de {total})"
        )

    def obter_tarefa_selecionada(self):

        selecionados = self.tabela.selection()

        if selecionados:
            try:
                for tarefa in tarefas.carregar_tarefas():
                    if tarefa["id"] == selecionados[0]:
                        return tarefa
            except (ValueError, OSError) as erro:
                messagebox.showerror("Erro", str(erro))
                return None

        messagebox.showwarning("Atenção", "Selecione uma tarefa na tabela.")
        return None

    def executar(self, acao, id_tarefa, mensagem):

        try:
            acao(id_tarefa)
        except (ValueError, OSError) as erro:
            messagebox.showerror("Erro", str(erro))
            return

        self.atualizar_tabela()
        self.mostrar_aviso(mensagem)

    def concluir(self):

        tarefa = self.obter_tarefa_selecionada()

        if tarefa is None:
            return

        if tarefa.get("concluida", False):
            messagebox.showinfo("Informação", "Essa tarefa já está concluída.")
            return

        self.executar(
            tarefas.concluir_tarefa, tarefa["id"],
            "Tarefa concluída com sucesso!"
        )

    def reabrir(self):

        tarefa = self.obter_tarefa_selecionada()

        if tarefa is None:
            return

        if not tarefa.get("concluida", False):
            messagebox.showinfo("Informação", "Essa tarefa já está pendente.")
            return

        self.executar(tarefas.reabrir_tarefa, tarefa["id"], "Tarefa reaberta!")

    def excluir(self):

        tarefa = self.obter_tarefa_selecionada()

        if tarefa is None:
            return

        if messagebox.askyesno(
            "Confirmar exclusão",
            "Deseja realmente apagar esta tarefa?\n\n"
            + str(tarefa.get("descricao", ""))
        ):
            self.executar(
                tarefas.excluir_tarefa, tarefa["id"],
                "Tarefa apagada com sucesso!"
            )

    def editar(self):

        tarefa = self.obter_tarefa_selecionada()

        if tarefa is None:
            return

        # Sem tamanho fixo: a janela se ajusta ao conteúdo
        janela_edicao = tk.Toplevel(self.janela)
        janela_edicao.title("Editar tarefa")
        janela_edicao.configure(bg=self.cores["fundo"])
        janela_edicao.resizable(False, False)
        janela_edicao.transient(self.janela)

        corpo = ttk.Frame(janela_edicao, padding=24)
        corpo.pack(fill="both", expand=True)

        ttk.Label(
            corpo, text="Editar tarefa", font=(FONTE, 16, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 14))

        ttk.Label(corpo, text="Descrição", style="Sub.TLabel").grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(0, 4)
        )
        entrada = ttk.Entry(corpo, width=48, font=(FONTE, 11))
        entrada.grid(row=2, column=0, columnspan=2, sticky="ew")
        entrada.insert(0, tarefa.get("descricao", ""))

        ttk.Label(corpo, text="Prioridade", style="Sub.TLabel").grid(
            row=3, column=0, sticky="w", pady=(12, 4)
        )
        ttk.Label(
            corpo, text="Prazo (DD/MM/AAAA)", style="Sub.TLabel"
        ).grid(row=3, column=1, sticky="w", pady=(12, 4), padx=(12, 0))

        prioridade = ttk.Combobox(
            corpo, values=tarefas.PRIORIDADES, state="readonly",
            font=(FONTE, 10)
        )
        prioridade.grid(row=4, column=0, sticky="ew")
        prioridade.set(tarefa.get("prioridade", "Média"))

        prazo = ttk.Entry(corpo, width=20, font=(FONTE, 11))
        prazo.grid(row=4, column=1, sticky="ew", padx=(12, 0))
        prazo.insert(0, tarefas.formatar_data(tarefa.get("prazo", "")))

        corpo.columnconfigure(0, weight=1, uniform="campos")
        corpo.columnconfigure(1, weight=1, uniform="campos")

        def salvar():
            try:
                tarefas.editar_tarefa(
                    tarefa["id"], entrada.get(),
                    prioridade.get(), prazo.get()
                )
            except (ValueError, OSError) as erro:
                messagebox.showerror("Erro", str(erro), parent=janela_edicao)
                return

            janela_edicao.destroy()
            self.atualizar_tabela()
            self.mostrar_aviso("Tarefa editada com sucesso!")

        botoes = ttk.Frame(corpo)
        botoes.grid(row=5, column=0, columnspan=2, sticky="e", pady=(20, 0))

        ttk.Button(
            botoes, text="Cancelar", command=janela_edicao.destroy,
            cursor="hand2"
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            botoes, text="Salvar alterações", command=salvar,
            style="Primary.TButton", cursor="hand2"
        ).pack(side="left")

        janela_edicao.bind("<Return>", lambda e: salvar())
        janela_edicao.bind("<Escape>", lambda e: janela_edicao.destroy())

        # Centraliza a janela de edição sobre a janela principal
        janela_edicao.update_idletasks()
        x = (self.janela.winfo_rootx()
             + (self.janela.winfo_width() - janela_edicao.winfo_width()) // 2)
        y = (self.janela.winfo_rooty()
             + (self.janela.winfo_height() - janela_edicao.winfo_height()) // 2)
        janela_edicao.geometry(f"+{max(x, 0)}+{max(y, 0)}")

        janela_edicao.wait_visibility()
        janela_edicao.grab_set()
        entrada.focus_set()


# ==========================================
# INICIAR A APLICAÇÃO
# ==========================================

if __name__ == "__main__":

    janela = tk.Tk()
    app = GerenciadorTarefas(janela)
    janela.mainloop()