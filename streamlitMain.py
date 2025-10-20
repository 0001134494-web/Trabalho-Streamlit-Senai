import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

st.markdown("""     
            <nav>
                <ul>
                    <li>Sobre nós</li>
                    <li>Projetos</li>
                    <li>Desenvolvedores</li>
                </ul>
            </nav>
            <div class="container">
                <h1 class="title">csv tech</h1>
                <hr style="margin-bottom: 200px;">
                <h2>Analizador de funcionamento<br>Das Máquinas</h2>
            </div>

""",
unsafe_allow_html=True)


# Leitor de csv

arquivo_csv = st.file_uploader("ADICIONAR CSV",type="csv")

if arquivo_csv is None:

    st.error("Arquivo não encontrado!")
else:

    st.success("Sucesso!")

    df = pd.read_csv(arquivo_csv.name,sep=",",header=0,parse_dates=True)
    st.dataframe(df)
    st.html("""<div class="relatorio"> 
            <h1>Customizar:</h1>
            </div>""")
    
    escolha = st.radio("OPÇÃO:", ["Adicionar","Remover","Gráficos"],None)

    if escolha == "Adicionar": # Se escolher adicionar

        st.html("""<hr style="margin-bottom: 30px;">""")  # ---------- >   Título da escolha em html
        st.html("""<div class="relatorioTitle">
                <h2>Adicionar</h2>
                </div>""")
        st.html("""<hr style="margin-bottom: 30px;">""")

        st.dataframe(df)

        #Informações do df

        data = st.date_input("Data de registro: ")

        maquinaTipo = st.text_input("Tipo da Máquina")
        

        turno = st.selectbox("Turno : ", ["Manhã","Tarde","Noite","Madrugada"],None,placeholder=" ")
        

        pecaProduzida = st.number_input("Peças Produzidas",step=1,min_value=0)
        

        pecaDanificada = st.number_input("Peças Danificadas",step=1,max_value=pecaProduzida,min_value=0)

        alterar = st.button("Alterar Modificações?",)

        if alterar and maquinaTipo is not None and turno is not None and pecaProduzida != 0:

            novo = {
                "Data":[data],
                "Máquina":[maquinaTipo],
                "Turno":[turno],
                "Peças Produzidas":[pecaProduzida],
                "Peças Defeituosas":[pecaDanificada]
            }

            novo_df = pd.DataFrame(novo)
            df = pd.concat([df,novo_df],ignore_index=True)
            df = df.reset_index(drop=True)
            df.to_csv(arquivo_csv.name,index=False) # Atualização do df
    
            st.success("Sucesso!")
            st.dataframe(df)
        else:
            st.error("Preencha os campos!")

    elif escolha == "Remover":  

        st.html("""<hr style="margin-bottom: 30px;">""")  # ---------- >   Título da escolha em html
        st.html("""<div class="relatorioTitle">
                <h2>Remover</h2>
                </div>""")
        st.html("""<hr style="margin-bottom: 30px;">""")

        st.dataframe(df)

        dataRemover = st.date_input("Data a ser removida")
        turnoRemover = st.selectbox("Remover turno",["Manhã","Tarde","Noite","Madrugada"])
        maquinaRemover = st.text_input("Remover Máquina")

        buttonRemover = st.button("Remover")

        if buttonRemover:
            df = df.loc[
            (df["Data"] != dataRemover) &
            (df["Turno"] != turnoRemover) &
            (df["Máquina"] != maquinaRemover)
            ]

            df = df.reset_index(drop=True)
            df.to_csv(arquivo_csv.name, index=False)

            st.dataframe(df)
 

    elif escolha == "Gráficos":  # Escolha Gráficos

        st.html("""<hr style="margin-bottom: 30px;">""") # ---------- >   Título da escolha em html
        st.html("""<div class="relatorioTitle">
                <h2>Gráficos</h2>
                </div>""")
        st.html("""<hr style="margin-bottom: 30px;">""")

        st.dataframe(df)

        st.html("""<hr style="margin: 30px 0 80px 0;">""")

        filtro = st.sidebar.radio("O que deseja Filtrar ?", ["Produção por máquina",
                                            "Taxa de defeitos",
                                            "Um intervalo de datas (Geral)",
                                            "Turno Produtivo",
                                            "Eficiência Total"],None)
        # Filtros

        # Produção por Máquina

        if filtro == "Produção por máquina":

            mq = st.sidebar.selectbox("Selecionar máquina",df["Máquina"].unique())

            buttonFiltrar = st.sidebar.button("Filtrar")

            if buttonFiltrar:

                x = df[df["Máquina"] == mq]
                x = x.sort_values(by=["Data"])

                y = x["Peças Produzidas"]

                fig1, ax1 = plt.subplots(figsize=(8,8))

                cores = ["green" if peca_prod > 400 else ("yellow" if peca_prod > 200 else "red")for peca_prod in y]

                ax1.set_title(f"Número de produção da {mq}")
                ax1.set_xlabel(f"Data")
                ax1.set_ylabel(f"Produção")

                ax1.bar(x["Data"],y,color=cores)
                ax1.grid(axis="y",linestyle="--",alpha=0.5)
                plt.xticks(rotation=45, ha="right")

                for i,valor in enumerate(y):
                    ax1.text(i,valor+4,str(round(valor,2)),ha="center",va="bottom")

                plt.tight_layout()
                st.pyplot(fig1)


                st.text(f"O Maior número de produção foi de :{y.max()}")
                st.text(f"O Maior número de peças danificadas foi de :{x['Peças Defeituosas'].max()}")
                st.text(f"O Menor número de produção foi de :{y.min()}")
                st.text(f"A média de produção foi de :{np.round(y.sum()/len(y),2)}")

                
        elif filtro == "Eficiência Total":

                x = df.groupby("Máquina").sum() # Soma cada máquina separada

                x["Eficiência"] = x["Peças Produzidas"]/(x["Peças Produzidas"]+x["Peças Defeituosas"])*100

                fig2, ax2 = plt.subplots(figsize=(8,8))

                cores=["green" if ef >= 90 else "yellow" if ef >= 70 else "red" for ef in x["Eficiência"]]

                ax2.set_title(f"Eficiência de cada Máquina (%)")

                ax2.bar(x.index,x["Eficiência"],color=cores)
                ax2.grid(axis="y",linestyle="--",alpha=0.5)
                plt.xticks(rotation=45, ha="right")

                for i,valor in enumerate(x["Eficiência"]):
                    ax2.text(i,valor,str(round(valor,2))+"%",ha="center",va="bottom")

                plt.tight_layout()
                st.pyplot(fig2)

                e_g=round(df["Peças Produzidas"].sum() / (df["Peças Produzidas"].sum() + 
                                                      df["Peças Defeituosas"].sum()) * 100,2)
                               
                st.text(f"A eficiência geral foi de :{e_g}%")

        elif filtro == "Taxa de defeitos":


            x = df.groupby("Máquina").sum()
            x["Taxa de defeitos"] = x["Peças Defeituosas"]/(x["Peças Produzidas"]+x["Peças Defeituosas"])*100

            fig3, ax3 = plt.subplots(figsize=(8,8))

            ax3.set_title(f"Taxa de defeito das Máquinas (%)")

            cores = ["green" if tx < 10 else ("yellow" if tx < 40 else "red") for tx in x["Taxa de defeitos"]]
            ax3.bar(x.index,x["Taxa de defeitos"],color=cores)
            ax3.grid(axis="y",linestyle="--",alpha=0.5)

            for i,valor in enumerate(x["Taxa de defeitos"]):
                    ax3.text(i,valor,str(round(valor,2))+"%",ha="center",va="bottom")


            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()
            st.pyplot(fig3)

            tx = x["Peças Defeituosas"].sum() / (x["Peças Produzidas"].sum()+x["Peças Defeituosas"].sum())*100
            st.text(f"A Taxa de defeito geral foi de {round(tx,)}%")

        elif filtro == "Um intervalo de datas (Geral)":

            data_1 = st.sidebar.selectbox("Selecionar Data Inicial",df["Data"].unique())
            data_2 = st.sidebar.selectbox("Selecionar Data Final",df["Data"].unique())

            buttonFiltrar = st.sidebar.button("Filtrar")

            if buttonFiltrar:

                cp = df.copy()
                cp = cp.sort_values(by=["Data"])
                cp = cp[(cp["Data"] >= data_1) & (cp["Data"] <= data_2)]
                
                df_pd = cp.groupby("Máquina")[["Peças Produzidas","Peças Defeituosas"]].sum()

                fig4, ax4 = plt.subplots(figsize=(8,8))
                
                df_pd.plot(ax=ax4,title="Produzidas e Defeituosas")
                ax4.grid(linestyle="--",alpha=0.5,axis="y")

                plt.tight_layout()
                st.pyplot(fig4)

        elif filtro == "Turno Produtivo":

            x = df.groupby("Turno").sum()
            x["Produtividade"] = x["Peças Produzidas"]/(x["Peças Produzidas"]+x["Peças Defeituosas"])*100


            fig5,ax5 = plt.subplots(figsize=(8,8))
            cores = ["green" if pr >= 90 else ("yellow" if pr >= 70 else "red") for pr in x["Produtividade"]]
            ax5.bar(x.index,x["Produtividade"],color=cores,width=0.8)
            ax5.grid(linestyle="--",alpha=0.4,axis="y")
            ax5.set_title("Produtividade por Turno (%)")

            for i,valor in enumerate(x["Produtividade"]):
                    ax5.text(i,valor+1,str(round(valor,2))+"%",ha="center",va="bottom")


            plt.tight_layout()
            plt.xticks(rotation=45, ha="right")

            st.pyplot(fig5)


            




                
                





                        




# CSS

st.markdown("""
<style>
    .relatorioTitle {
        margin-bottom: 60px;
        text-align: center;
        font-size: 50px;
        text-transform: uppercase;
        text-shadow: 4px 3px 6px grey;
        animation: fadeEnterLeft 2s ease-in-out;
    }

    .relatorio {
        margin-bottom: 50px;
        text-align: center;
        font-size: 50px;
        text-transform: uppercase;
        text-shadow: 7px 4px 10px aliceblue;
        animation: fadeEnterRight 2s ease-in-out;
    }

    h1.title {
        font-size: 7rem;
        text-transform: uppercase;
        animation: pulse 3s infinite;
        text-align: center;
        margin-top: 90px;
        font-weight: bold;
        margin-bottom: 200px;
        text-shadow: 0 0 10px white,
                     0 0 25px white,
                     0 0 35px white;
    }

    .container h2 {
        text-transform: uppercase;
        text-align: center;
        font-size: 40px;
        font-style: italic;
        font-weight: 700;
    }

    label {
        font-size: 20px;
        transition: all 0.5s ease;
    }

    label:hover {
        text-decoration: underline;
    }

    button {
        transition: all 0.3s ease;
    }

    button:active {
        opacity: 0.3;
    }

    button:hover {
        transform: scale(1.2);
    }

    nav {
        display: flex;
        justify-content: space-evenly;
        font-size: 20px;
        background: linear-gradient(to bottom, white, aliceblue);
        color: black;
        border-radius: 20px; 
        box-shadow: 0 0 10px rgba(255,255,255,0.8);
        font-family: Arial;
        max-height: 55px;
        padding: 10px;
    }

    ul {
        list-style: none;
        display: flex;
        gap: 20px;
        padding: 0;
        margin: 0;
    }

    li {
        transition: all 0.5s ease;
    }

    li:hover {  
        border-bottom: 2px solid;
        cursor: pointer;
    }
            
    @keyframes fadeEnterLeft {
    0% { opacity: 0; transform: translateX(200px); }
    }

    @keyframes fadeEnterRight {
    0% { opacity: 0; transform: translateX(-200px); }
    }

    @keyframes pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(0.95); }
    }
</style>
""", unsafe_allow_html=True)
