
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)
ARQUIVO = 'transacoes.csv'

if not os.path.exists(ARQUIVO):
    df = pd.DataFrame(columns=['tipo', 'valor', 'categoria', 'data'])
    df.to_csv(ARQUIVO, index=False)

def registrar(tipo, valor, categoria):
    df = pd.read_csv(ARQUIVO)
    nova = {
        'tipo': tipo,
        'valor': float(valor),
        'categoria': categoria,
        'data': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    df.loc[len(df)] = nova
    df.to_csv(ARQUIVO, index=False)

def calcular_saldo():
    df = pd.read_csv(ARQUIVO)
    total_receita = df[df['tipo'] == 'receita']['valor'].sum()
    total_gasto = df[df['tipo'] == 'gasto']['valor'].sum()
    return total_receita - total_gasto

def listar_transacoes(qtd=5):
    df = pd.read_csv(ARQUIVO)
    ultimas = df.tail(qtd)
    return '\n'.join([f"{row['tipo']} R${row['valor']} - {row['categoria']}" for _, row in ultimas.iterrows()])

@app.route("/whatsapp", methods=['POST'])
def bot():
    msg = request.form.get('Body').strip().lower()
    resposta = MessagingResponse()

    try:
        if msg.startswith("gasto"):
            _, valor, categoria = msg.split(maxsplit=2)
            registrar("gasto", valor, categoria)
            resposta.message(f"✅ Gasto de R${valor} registrado em '{categoria}'.")
        elif msg.startswith("receita"):
            _, valor, categoria = msg.split(maxsplit=2)
            registrar("receita", valor, categoria)
            resposta.message(f"💰 Receita de R${valor} registrada em '{categoria}'.")
        elif msg == "saldo":
            saldo = calcular_saldo()
            resposta.message(f"📊 Seu saldo atual é R$ {saldo:.2f}")
        elif msg == "listar":
            resposta.message("📋 Últimas transações:\n" + listar_transacoes())
        else:
            resposta.message("Comandos:\n- gasto 30 mercado\n- receita 1000 salário\n- saldo\n- listar")
    except:
        resposta.message("⚠️ Erro. Use o formato: gasto 50 mercado")

    return str(resposta)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
