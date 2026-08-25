from datetime import datetime, timedelta
import tkinter as tk
from tkinter import messagebox, ttk


class CartaoEvolutionApp:

  def __init__(self, root):
    self.root = root
    self.root.title("Gestão de Caixa & Cartão Evolution")
    self.root.geometry("820x600")
    self.root.resizable(False, False)

    # Dados em memória
    self.compras = []
    self.caixa = []

    self.criar_interface()

  def criar_interface(self):
    lbl_titulo = tk.Label(
        self.root,
        text="💳 Controle de Cartão e Caixa - Empresa Evolution",
        font=("Segoe UI", 13, "bold"),
    )
    lbl_titulo.pack(pady=10)

    notebook = ttk.Notebook(self.root)
    notebook.pack(fill="both", expand=True, padx=10, pady=5)

    self.aba_compras = ttk.Frame(notebook)
    self.aba_projecao = ttk.Frame(notebook)
    self.aba_caixa = ttk.Frame(notebook)

    notebook.add(self.aba_compras, text="📝 Lançar Compras")
    notebook.add(self.aba_projecao, text="📊 Projeção de Faturas")
    notebook.add(self.aba_caixa, text="💰 Caixa & Antecipação")

    self.montar_aba_compras()
    self.montar_aba_projecao()
    self.montar_aba_caixa()

  # ==========================================
  # ABA 1: LANÇAR COMPRAS
  # ==========================================
  def montar_aba_compras(self):
    frame_form = tk.LabelFrame(
        self.aba_compras, text="Nova Compra", font=("Segoe UI", 10, "bold")
    )
    frame_form.pack(fill="x", padx=10, pady=10)

    tk.Label(frame_form, text="Descrição (Ex: Fornecedor X):").grid(
        row=0, column=0, sticky="w", padx=5, pady=5
    )
    self.ent_desc = tk.Entry(frame_form, width=30)
    self.ent_desc.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_form, text="Valor Total (R$):").grid(
        row=1, column=0, sticky="w", padx=5, pady=5
    )
    self.ent_valor = tk.Entry(frame_form, width=30)
    self.ent_valor.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(frame_form, text="Nº de Parcelas:").grid(
        row=2, column=0, sticky="w", padx=5, pady=5
    )
    self.ent_parcelas = tk.Entry(frame_form, width=30)
    self.ent_parcelas.insert(0, "1")
    self.ent_parcelas.grid(row=2, column=1, padx=5, pady=5)

    # Alterado para DD/MM/AAAA
    tk.Label(frame_form, text="Data da Compra (DD/MM/AAAA):").grid(
        row=3, column=0, sticky="w", padx=5, pady=5
    )
    self.ent_data = tk.Entry(frame_form, width=30)
    self.ent_data.insert(0, datetime.today().strftime("%d/%m/%Y"))
    self.ent_data.grid(row=3, column=1, padx=5, pady=5)

    tk.Label(
        frame_form, text="Dia Fechamento Fatura (ex: 10):"
    ).grid(row=4, column=0, sticky="w", padx=5, pady=5)
    self.ent_fechamento = tk.Entry(frame_form, width=30)
    self.ent_fechamento.insert(0, "10")
    self.ent_fechamento.grid(row=4, column=1, padx=5, pady=5)

    tk.Label(
        frame_form, text="Dia Vencimento Fatura (ex: 17):"
    ).grid(row=5, column=0, sticky="w", padx=5, pady=5)
    self.ent_vencimento = tk.Entry(frame_form, width=30)
    self.ent_vencimento.insert(0, "17")
    self.ent_vencimento.grid(row=5, column=1, padx=5, pady=5)

    btn_salvar = tk.Button(
        frame_form,
        text="Salvar Compra",
        bg="#4CAF50",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        command=self.salvar_compra,
    )
    btn_salvar.grid(row=6, column=0, columnspan=2, pady=10)

    # Tabela de Compras
    frame_tabela = tk.LabelFrame(
        self.aba_compras,
        text="Histórico de Compras",
        font=("Segoe UI", 10, "bold"),
    )
    frame_tabela.pack(fill="both", expand=True, padx=10, pady=5)

    cols = ("ID", "Descrição", "Valor Total", "Parcelas", "Vencimento Inicial")
    self.tree_compras = ttk.Treeview(
        frame_tabela, columns=cols, show="headings", height=8
    )
    for col in cols:
      self.tree_compras.heading(col, text=col)
      self.tree_compras.column(col, width=140)
    self.tree_compras.pack(fill="both", expand=True, padx=5, pady=5)

  def salvar_compra(self):
    try:
      desc = self.ent_desc.get()
      valor = float(self.ent_valor.get().replace(",", "."))
      parcelas = int(self.ent_parcelas.get())
      # Leitura adaptada para o formato DD/MM/YYYY
      data_compra = datetime.strptime(self.ent_data.get(), "%d/%m/%Y")
      dia_fech = int(self.ent_fechamento.get())
      dia_venc = int(self.ent_vencimento.get())

      if not desc:
        raise ValueError("A descrição não pode estar vazia.")

      mes_venc = data_compra.month
      ano_venc = data_compra.year
      if data_compra.day > dia_fech:
        mes_venc += 1
        if mes_venc > 12:
          mes_venc = 1
          ano_venc += 1

      venc_inicial = datetime(ano_venc, mes_venc, dia_venc)

      self.compras.append({
          "id": len(self.compras) + 1,
          "descricao": desc,
          "valor_total": valor,
          "parcelas": parcelas,
          "vencimento_inicial": venc_inicial,
      })

      self.tree_compras.insert(
          "",
          "end",
          values=(
              len(self.compras),
              desc,
              f"R$ {valor:.2f}",
              parcelas,
              venc_inicial.strftime("%m/%Y"),
          ),
      )
      self.atualizar_projecao()

      self.ent_desc.delete(0, tk.END)
      self.ent_valor.delete(0, tk.END)
      messagebox.showinfo("Sucesso", "Compra cadastrada com sucesso!")
    except Exception as e:
      messagebox.showerror(
          "Erro nos Dados",
          f"Verifique se a data está no formato DD/MM/AAAA e os valores corretos.\nDetalhes: {e}",
      )

  # ==========================================
  # ABA 2: PROJEÇÃO DE FATURAS
  # ==========================================
  def montar_aba_projecao(self):
    lbl_info = tk.Label(
        self.aba_projecao,
        text=(
            "Projeção automática de parcelas e meta de caixa semanal (1 mês"
            " antes):"
        ),
        font=("Segoe UI", 9),
    )
    lbl_info.pack(anchor="w", padx=10, pady=10)

    cols = ("Mês Fatura", "Compra", "Parcela", "Valor Parcela", "Meta Semanal")
    self.tree_proj = ttk.Treeview(
        self.aba_projecao, columns=cols, show="headings", height=15
    )
    for col in cols:
      self.tree_proj.heading(col, text=col)
      self.tree_proj.column(col, width=140)
    self.tree_proj.pack(fill="both", expand=True, padx=10, pady=5)

  def atualizar_projecao(self):
    for item in self.tree_proj.get_children():
      self.tree_proj.delete(item)

    for c in self.compras:
      val_parc = c["valor_total"] / c["parcelas"]
      for i in range(c["parcelas"]):
        venc_parc = c["vencimento_inicial"] + timedelta(days=30 * i)
        mes_ano = venc_parc.strftime("%m/%Y")
        meta_semanal = val_parc / 4

        self.tree_proj.insert(
            "",
            "end",
            values=(
                mes_ano,
                c["descricao"],
                f"{i+1}/{c['parcelas']}",
                f"R$ {val_parc:.2f}",
                f"R$ {meta_semanal:.2f}",
            ),
        )

  # ==========================================
  # ABA 3: CAIXA E ANTECIPAÇÃO
  # ==========================================
  def montar_aba_caixa(self):
    frame_form = tk.LabelFrame(
        self.aba_caixa,
        text="Registrar Depósito Semanal no Caixa",
        font=("Segoe UI", 10, "bold"),
    )
    frame_form.pack(fill="x", padx=10, pady=10)

    tk.Label(frame_form, text="Fatura Alvo (MM/AAAA):").grid(
        row=0, column=0, sticky="w", padx=5, pady=5
    )
    self.ent_ref_caixa = tk.Entry(frame_form, width=25)
    self.ent_ref_caixa.insert(0, datetime.today().strftime("%m/%Y"))
    self.ent_ref_caixa.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_form, text="Valor Depositado (R$):").grid(
        row=1, column=0, sticky="w", padx=5, pady=5
    )
    self.ent_val_caixa = tk.Entry(frame_form, width=25)
    self.ent_val_caixa.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(frame_form, text="Destino do Caixa:").grid(
        row=2, column=0, sticky="w", padx=5, pady=5
    )
    self.combo_destino = ttk.Combobox(
        frame_form,
        values=[
            "Cobertura Fatura Atual",
            "⚡ Antecipação Fatura Posterior",
        ],
        width=23,
        state="readonly",
    )
    self.combo_destino.current(0)
    self.combo_destino.grid(row=2, column=1, padx=5, pady=5)

    btn_caixa = tk.Button(
        frame_form,
        text="Adicionar ao Caixa",
        bg="#2196F3",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        command=self.salvar_caixa,
    )
    btn_caixa.grid(row=3, column=0, columnspan=2, pady=10)

    frame_hist = tk.LabelFrame(
        self.aba_caixa,
        text="Histórico e Saldos do Caixa",
        font=("Segoe UI", 10, "bold"),
    )
    frame_hist.pack(fill="both", expand=True, padx=10, pady=5)

    cols = ("ID", "Fatura Alvo", "Valor", "Destino")
    self.tree_caixa = ttk.Treeview(
        frame_hist, columns=cols, show="headings", height=6
    )
    for col in cols:
      self.tree_caixa.heading(col, text=col)
      self.tree_caixa.column(col, width=170)
    self.tree_caixa.pack(fill="both", expand=True, padx=5, pady=5)

    self.lbl_totais = tk.Label(
        frame_hist,
        text="Caixa Fatura Atual: R$ 0.00  |  ⚡ Antecipação Posterior: R$ 0.00",
        font=("Segoe UI", 10, "bold"),
        fg="#333",
    )
    self.lbl_totais.pack(pady=5)

  def salvar_caixa(self):
    try:
      ref = self.ent_ref_caixa.get()
      val = float(self.ent_val_caixa.get().replace(",", "."))
      destino = self.combo_destino.get()

      self.caixa.append({
          "id": len(self.caixa) + 1,
          "ref": ref,
          "valor": val,
          "destino": destino,
      })

      self.tree_caixa.insert(
          "", "end", values=(len(self.caixa), ref, f"R$ {val:.2f}", destino)
      )
      self.atualizar_totais_caixa()

      self.ent_val_caixa.delete(0, tk.END)
      messagebox.showinfo("Sucesso", "Valor registrado no caixa com sucesso!")
    except Exception as e:
      messagebox.showerror(
          "Erro", f"Preencha o valor corretamente.\nDetalhes: {e}"
      )

  def atualizar_totais_caixa(self):
    total_atual = sum(
        item["valor"]
        for item in self.caixa
        if item["destino"] == "Cobertura Fatura Atual"
    )
    total_antecipado = sum(
        item["valor"]
        for item in self.caixa
        if item["destino"] == "⚡ Antecipação Fatura Posterior"
    )

    self.lbl_totais.config(
        text=(
            f"Caixa Fatura Atual: R$ {total_atual:.2f}  |  ⚡ Antecipação"
            f" Posterior: R$ {total_antecipado:.2f}"
        )
    )


if __name__ == "__main__":
  root = tk.Tk()
  app = CartaoEvolutionApp(root)
  root.mainloop()
