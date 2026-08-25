from datetime import datetime, timedelta
import pandas as pd
import streamlit as st

# Configuração da página para celular e desktop
st.set_page_config(
    page_title="Gestão de Caixa & Cartão Evolution", page_icon="💳", layout="wide"
)

st.title("💳 Controle de Cartão e Caixa - Empresa Evolution")

# Inicializar dados na sessão (para não apagar quando recarregar)
if "compras" not in st.session_state:
  st.session_state.compras = []
if "caixa" not in st.session_state:
  st.session_state.caixa = []

# Criar Abas no navegador
aba1, aba2, aba3 = st.tabs(
    ["📝 Lançar Compras", "📊 Projeção de Faturas", "💰 Caixa & Antecipação"]
)

# ==========================================
# ABA 1: LANÇAR COMPRAS
# ==========================================
with aba1:
  st.subheader("Nova Compra")

  col1, col2 = st.columns(2)
  with col1:
    desc = st.text_input("Descrição (Ex: Fornecedor X)")
    valor_str = st.text_input("Valor Total (R$)", value="0.00")
    parcelas = st.number_input(
        "Nº de Parcelas", min_value=1, max_value=72, value=1
    )

  with col2:
    data_compra_str = st.text_input(
        "Data da Compra (DD/MM/AAAA)",
        value=datetime.today().strftime("%d/%m/%Y"),
    )
    dia_fech = st.number_input(
        "Dia Fechamento Fatura", min_value=1, max_value=31, value=10
    )
    dia_venc = st.number_input(
        "Dia Vencimento Fatura", min_value=1, max_value=31, value=17
    )

  if st.button("Salvar Compra", type="primary"):
    try:
      valor = float(valor_str.replace(",", "."))
      data_compra = datetime.strptime(data_compra_str, "%d/%m/%Y")

      if not desc:
        st.error("A descrição não pode estar vazia.")
      else:
        mes_venc = data_compra.month
        ano_venc = data_compra.year
        if data_compra.day > dia_fech:
          mes_venc += 1
          if mes_venc > 12:
            mes_venc = 1
            ano_venc += 1

        venc_inicial = datetime(ano_venc, mes_venc, dia_venc)

        st.session_state.compras.append({
            "id": len(st.session_state.compras) + 1,
            "descricao": desc,
            "valor_total": valor,
            "parcelas": parcelas,
            "vencimento_inicial": venc_inicial,
        })
        st.success("Compra cadastrada com sucesso!")
    except Exception as e:
      st.error(
          f"Verifique se a data está no formato DD/MM/AAAA e o valor correto."
          f" Erro: {e}"
      )

  st.divider()
  st.subheader("Histórico de Compras")
  if st.session_state.compras:
    df_compras = pd.DataFrame(st.session_state.compras)
    df_compras["vencimento_inicial"] = pd.to_datetime(
        df_compras["vencimento_inicial"]
    ).dt.strftime("%m/%Y")
    st.dataframe(df_compras, use_container_width=True)
  else:
    st.info("Nenhuma compra cadastrada ainda.")

# ==========================================
# ABA 2: PROJEÇÃO DE FATURAS
# ==========================================
with aba2:
  st.subheader("Projeção Automática de Parcelas")
  st.write("Meta de caixa semanal sugerida (1 mês antes do vencimento):")

  if st.session_state.compras:
    projecoes = []
    for c in st.session_state.compras:
      val_parc = c["valor_total"] / c["parcelas"]
      for i in range(c["parcelas"]):
        venc_parc = c["vencimento_inicial"] + timedelta(days=30 * i)
        mes_ano = venc_parc.strftime("%m/%Y")
        meta_semanal = val_parc / 4
        projecoes.append({
            "Mês Fatura": mes_ano,
            "Compra": c["descricao"],
            "Parcela": f"{i+1}/{c['parcelas']}",
            "Valor Parcela": f"R$ {val_parc:.2f}",
            "Meta Semanal": f"R$ {meta_semanal:.2f}",
        })
    df_proj = pd.DataFrame(projecoes)
    st.dataframe(df_proj, use_container_width=True)
  else:
    st.info("Cadastre compras na aba anterior para ver a projeção.")

# ==========================================
# ABA 3: CAIXA E ANTECIPAÇÃO
# ==========================================
with aba3:
  st.subheader("Registrar Depósito Semanal no Caixa")

  col1, col2, col3 = st.columns(3)
  with col1:
    ref_caixa = st.text_input(
        "Fatura Alvo (MM/AAAA)", value=datetime.today().strftime("%m/%Y")
    )
  with col2:
    val_caixa_str = st.text_input("Valor Depositado (R$)", value="0.00", key="vc")
  with col3:
    destino = st.selectbox(
        "Destino do Caixa",
        ["Cobertura Fatura Atual", "⚡ Antecipação Fatura Posterior"],
    )

  if st.button("Adicionar ao Caixa", type="primary"):
    try:
      val_c = float(val_caixa_str.replace(",", "."))
      st.session_state.caixa.append({
          "id": len(st.session_state.caixa) + 1,
          "ref": ref_caixa,
          "valor": val_c,
          "destino": destino,
      })
      st.success("Valor adicionado ao caixa com sucesso!")
    except Exception as e:
      st.error(f"Erro ao registrar valor: {e}")

  st.divider()
  st.subheader("Saldos e Histórico")

  total_atual = sum(
      item["valor"]
      for item in st.session_state.caixa
      if item["destino"] == "Cobertura Fatura Atual"
  )
  total_antecipado = sum(
      item["valor"]
      for item in st.session_state.caixa
      if item["destino"] == "⚡ Antecipação Fatura Posterior"
  )

  m1, m2 = st.columns(2)
  m1.metric("Caixa Fatura Atual", f"R$ {total_atual:.2f}")
  m2.metric("⚡ Antecipação Posterior", f"R$ {total_antecipado:.2f}")

  if st.session_state.caixa:
    st.dataframe(pd.DataFrame(st.session_state.caixa), use_container_width=True)
