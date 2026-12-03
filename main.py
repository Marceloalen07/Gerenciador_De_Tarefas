import tkinter as tk
from tkinter import ttk, messagebox
import tarefas


class GerenciadorTarefas:

    def __init__(self, janela):
        self.janela = janela
        self.tema_escuro = False

        self.janela.title("Gerenciador de Tarefas")
        self.ajustar_janela()

        self.configurar_estilo()
        self.criar_interface()
        self.aplicar_tema()
        self.atualizar_tabela()

    def ajustar_janela(self):
        # O tamanho da janela se adapta ao tamanho da tela
        largura = min(1200, self.janela.winfo_screenwidth() - 40)
        altura = min(800, self.janela.winfo_screenheight() - 100)

        self.janela.geometry(f"{largura}x{altura}+10+10")
        self.janela.minsize(min(950, largura), min(600, altura))

    # ======================================
    # TEMA
    # ======================================

    def configurar_estilo(self):
        self.estilo = ttk.Style()
        self.estilo.theme_use("clam")

    def aplicar_tema(self):

        if self.tema_escuro:
            c = {
                "fundo": "#202033", "painel": "#303047",
                "texto": "#ffffff", "entrada": "#41415a",
                "botao": "#45455f", "destaque": "#5a5a7a"
            }
        else:
            c = {
                "fundo": "#f2f3f5", "painel": "#ffffff",
                "texto": "#222222", "entrada": "#ffffff",
                "botao": "#e1e5eb", "destaque": "#cfd5de"
            }

        self.cores = c
        self.janela.configure(bg=c["fundo"])

        self.estilo.configure(
            ".", font=("Arial", 10),
            background=c["fundo"], foreground=c["texto"]
        )
        self.estilo.configure("TButton", padding=7, background=c["botao"])
        self.estilo.map("TButton", background=[("active", c["destaque"])])

        self.estilo.configure(
            "Treeview", rowheight=30, background=c["painel"],
            fieldbackground=c["painel"], foreground=c["texto"]
        )
        self.estilo.configure(
            "Treeview.Heading", padding=8, background=c["botao"]
        )
        self.estilo.map(
            "Treeview",
            background=[("selected", "#526b9b")],
            foreground=[("selected", "#ffffff")]
        )
        self.estilo.map(
            "Treeview.Heading", background=[("active", c["destaque"])]
        )

        self.estilo.configure(
            "TEntry", fieldbackground=c["entrada"],
            insertcolor=c["texto"]
        )
        self.estilo.configure(
            "TCombobox", fieldbackground=c["entrada"],
            background=c["botao"], arrowcolor=c["texto"]
        )
        self.estilo.map(
            "TCombobox",
            fieldbackground=[("readonly", c["entrada"])],
            foreground=[("readonly", c["texto"])],
            selectbackground=[("readonly", c["entrada"])],
            selectforeground=[("readonly", c["texto"])]
        )

        # Botões coloridos (ttk funciona em Windows, Linux e macOS)
        for nome, cor, cor_ativa in [
            ("Concluir", "#218838", "#176b2c"),
            ("Reabrir", "#2874a6", "#1b5275"),
            ("Editar", "#b9770e", "#935e0b"),
            ("Excluir", "#c0392b", "#922b21")
        ]:
            estilo = f"{nome}.TButton"
            self.estilo.configure(
                estilo, background=cor, foreground="#ffffff",
                font=("Arial", 11, "bold"), padding=12
            )
            self.estilo.map(estilo, background=[("active", cor_ativa)])

    def atualizar_tema(self):

        self.tema_escuro = not self.tema_escuro
        self.aplicar_tema()

        self.botao_tema.config(
            text="☀ Modo claro" if self.tema_escuro else "🌙 Modo escuro"
        )

    # ======================================
    # INTERFACE
    # ======================================

    def criar_interface(self):

        # CABEÇALHO

        cabecalho = ttk.Frame(self.janela)
        cabecalho.pack(fill="x", padx=20, pady=(12, 6))

        ttk.Label(
            cabecalho, text="GERENCIADOR DE TAREFAS",
            font=("Arial", 20, "bold")
        ).pack(side="left")

        self.botao_tema = ttk.Button(
            cabecalho, text="🌙 Modo escuro", command=self.atualizar_tema
        )
        self.botao_tema.pack(side="right")

        # ESTATÍSTICAS

        frame_stats = ttk.Frame(self.janela)
        frame_stats.pack(fill="x", padx=20, pady=4)

        self.cartoes = {}

        for chave, titulo in [
            ("total", "Total de tarefas"),
            ("pendentes", "Pendentes"),
            ("concluidas", "Concluídas"),
            ("atrasadas", "Atrasadas")
        ]:
            quadro = ttk.LabelFrame(frame_stats, text=titulo, padding=6)
            quadro.pack(side="left", fill="both", expand=True, padx=5)

            valor = ttk.Label(quadro, text="0", font=("Arial", 18, "bold"))
            valor.pack()

            self.cartoes[chave] = valor

        # CADASTRO

        cadastro = ttk.LabelFrame(
            self.janela, text="Cadastrar nova tarefa", padding=10
        )
        cadastro.pack(fill="x", padx=25, pady=6)

        ttk.Label(cadastro, text="Descrição:").grid(row=0, column=0, padx=5)

        self.entrada_descricao = ttk.Entry(cadastro)
        self.entrada_descricao.grid(row=0, column=1, sticky="ew", padx=5)

        ttk.Label(cadastro, text="Prioridade:").grid(row=0, column=2, padx=5)

        self.combo_prioridade = ttk.Combobox(
            cadastro, values=tarefas.PRIORIDADES,
            state="readonly", width=9
        )
        self.combo_prioridade.set("Média")
        self.combo_prioridade.grid(row=0, column=3, padx=5)

        ttk.Label(cadastro, text="Prazo (DD/MM/AAAA):").grid(
            row=0, column=4, padx=5
        )

        self.entrada_prazo = ttk.Entry(cadastro, width=12)
        self.entrada_prazo.grid(row=0, column=5, padx=5)

        ttk.Button(
            cadastro, text="Adicionar tarefa", command=self.adicionar
        ).grid(row=0, column=6, padx=5)

        cadastro.columnconfigure(1, weight=1)

        self.entrada_descricao.bind("<Return>", lambda e: self.adicionar())
        self.entrada_prazo.bind("<Return>", lambda e: self.adicionar())

        # PESQUISA E FILTROS

        filtros = ttk.LabelFrame(
            self.janela, text="Pesquisa e filtros", padding=10
        )
        filtros.pack(fill="x", padx=25, pady=6)

        ttk.Label(filtros, text="Pesquisar:").grid(row=0, column=0, padx=5)

        self.entrada_pesquisa = ttk.Entry(filtros)
        self.entrada_pesquisa.grid(row=0, column=1, sticky="ew", padx=5)
        self.entrada_pesquisa.bind(
            "<KeyRelease>", lambda e: self.atualizar_tabela()
        )

        ttk.Label(filtros, text="Status:").grid(row=0, column=2, padx=5)

        self.filtro_status = ttk.Combobox(
            filtros,
            values=["Todas", "Pendentes", "Concluídas", "Atrasadas"],
            state="readonly", width=11
        )
        self.filtro_status.set("Todas")
        self.filtro_status.grid(row=0, column=3, padx=5)

        ttk.Label(filtros, text="Prioridade:").grid(row=0, column=4, padx=5)

        self.filtro_prioridade = ttk.Combobox(
            filtros, values=["Todas"] + tarefas.PRIORIDADES,
            state="readonly", width=9
        )
        self.filtro_prioridade.set("Todas")
        self.filtro_prioridade.grid(row=0, column=5, padx=5)

        for combo in (self.filtro_status, self.filtro_prioridade):
            combo.bind(
                "<<ComboboxSelected>>", lambda e: self.atualizar_tabela()
            )

        ttk.Button(
            filtros, text="Limpar filtros", command=self.limpar_filtros
        ).grid(row=0, column=6, padx=5)

        filtros.columnconfigure(1, weight=1)

        # ÁREA DE AÇÕES
        # IMPORTANTE: é posicionada no rodapé ANTES da tabela,
        # para que o espaço dos botões fique sempre reservado.

        frame_acoes = ttk.LabelFrame(
            self.janela, text="Ações da tarefa selecionada", padding=10
        )
        frame_acoes.pack(side="bottom", fill="x", padx=25, pady=(6, 12))

        botoes = [
            ("✓ CONCLUIR", "Concluir", self.concluir),
            ("↩ REABRIR", "Reabrir", self.reabrir),
            ("✎ EDITAR", "Editar", self.editar),
            ("✗ EXCLUIR", "Excluir", self.excluir)
        ]

        for coluna, (texto, estilo, comando) in enumerate(botoes):
            ttk.Button(
                frame_acoes, text=texto, command=comando,
                style=f"{estilo}.TButton", cursor="hand2"
            ).grid(row=0, column=coluna, sticky="ew", padx=5)

            # Os quatro botões dividem a largura igualmente
            frame_acoes.columnconfigure(coluna, weight=1, uniform="acoes")

        # LISTA DE TAREFAS
        # Ocupa apenas o espaço que sobrar.

        frame_tabela = ttk.LabelFrame(
            self.janela, text="Lista de tarefas", padding=8
        )
        frame_tabela.pack(fill="both", expand=True, padx=25, pady=6)

        colunas = ("descricao", "prioridade", "status", "data", "prazo")

        self.tabela = ttk.Treeview(
            frame_tabela, columns=colunas, show="headings",
            selectmode="browse", height=3
        )

        for coluna, titulo, largura in [
            ("descricao", "Descrição da tarefa", 400),
            ("prioridade", "Prioridade", 110),
            ("status", "Status", 110),
            ("data", "Data de criação", 130),
            ("prazo", "Prazo", 120)
        ]:
            self.tabela.heading(coluna, text=titulo)
            self.tabela.column(
                coluna, width=largura,
                anchor="w" if coluna == "descricao" else "center"
            )

        barra = ttk.Scrollbar(
            frame_tabela, orient="vertical", command=self.tabela.yview
        )
        self.tabela.configure(yscrollcommand=barra.set)

        barra.pack(side="right", fill="y")
        self.tabela.pack(side="left", fill="both", expand=True)

        self.tabela.tag_configure("concluida", foreground="#20a05a")
        self.tabela.tag_configure("atrasada", foreground="#e74c3c")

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
        messagebox.showinfo("Sucesso", "Tarefa adicionada com sucesso!")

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
                status, tags = "Concluída", ("concluida",)
            elif atrasada:
                status, tags = "Atrasada", ("atrasada",)
            else:
                status, tags = "Pendente", ()

            self.tabela.insert(
                "", "end", iid=tarefa["id"], tags=tags,
                values=(
                    descricao,
                    prioridade,
                    status,
                    tarefas.formatar_data(tarefa.get("data_criacao", "")),
                    tarefas.formatar_data(tarefa.get("prazo", ""))
                    or "Sem prazo"
                )
            )

        # Mantém a tarefa selecionada depois de atualizar
        for item in selecionados:
            if self.tabela.exists(item):
                self.tabela.selection_set(item)
                self.tabela.focus(item)

        for chave, valor in estatisticas.items():
            self.cartoes[chave].config(text=str(valor))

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
        messagebox.showinfo("Sucesso", mensagem)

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

        corpo = ttk.Frame(janela_edicao, padding=20)
        corpo.pack(fill="both", expand=True)

        ttk.Label(corpo, text="Descrição:").pack(pady=(0, 5))
        entrada = ttk.Entry(corpo, width=45)
        entrada.pack()
        entrada.insert(0, tarefa.get("descricao", ""))

        ttk.Label(corpo, text="Prioridade:").pack(pady=(10, 5))
        prioridade = ttk.Combobox(
            corpo, values=tarefas.PRIORIDADES, state="readonly"
        )
        prioridade.pack()
        prioridade.set(tarefa.get("prioridade", "Média"))

        ttk.Label(corpo, text="Prazo (DD/MM/AAAA):").pack(pady=(10, 5))
        prazo = ttk.Entry(corpo, width=25)
        prazo.pack()
        prazo.insert(0, tarefas.formatar_data(tarefa.get("prazo", "")))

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
            messagebox.showinfo("Sucesso", "Tarefa editada!")

        ttk.Button(
            corpo, text="Salvar alterações", command=salvar
        ).pack(pady=(15, 0))

        janela_edicao.bind("<Return>", lambda e: salvar())
        janela_edicao.bind("<Escape>", lambda e: janela_edicao.destroy())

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