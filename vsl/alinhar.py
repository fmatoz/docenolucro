"""Estima o início de cada tela pela narração: acha as pausas reais (ffmpeg silencedetect)
e encaixa o fim de cada frase numa pausa, pelo número de sílabas. Gera tempos.json.
Uso: python alinhar.py   (depois ajuste fino no editor.html, se quiser)"""
import subprocess, re, json, os
FF = r"D:\ffmpeg-2026-11-26-git-17de9f8597-full_build\bin\ffmpeg.exe"
NARR = r"D:\Users\felip\Documents\LowTicket\Doce No Lucro\VSL\v2\narracao-final.mp3"
HERE = os.path.dirname(os.path.abspath(__file__))

# (tela que começa nesta frase ou None, frase)
F = [
 ("s1a","Se você vende bolo no pote a quinze reais, igual à sua concorrente…"),
 ("s1b","presta atenção, porque provavelmente você está trabalhando de graça."),
 ("s2","A maioria das confeiteiras faz a conta assim:"),
 (None,"leite condensado, chocolate, creme de leite… dá uns seis e vinte por pote."),
 (None,"Então sobram oito e oitenta."),(None,"Parece ótimo, né?"),
 ("s3a","Só que ninguém conta o pote."),(None,"A colher."),(None,"A etiqueta."),
 ("s3b","O gás, a energia."),(None,"E principalmente o seu tempo, as horas que você passa na cozinha."),
 ("s3c","Quando entra tudo isso, cada pote custa onze e quarenta."),
 (None,"E o que sobra pra você cai pra três e sessenta."),(None,"Menos da metade do que você imaginava."),
 ("s4","Foi exatamente isso que aconteceu com essa cliente."),
 (None,"Ela fez a conta e descobriu que um dos produtos dela dava três por cento de lucro."),(None,"Três por cento."),
 ("s5a","Por isso eu criei o Doce no Lucro, um app direto no seu celular."),
 ("s5","Você coloca os seus custos uma vez, e ele te mostra quanto cobrar e quanto sobra em cada doce."),
 ("s5b","No mesmo bolo no pote, ele mostra que o preço certo é dezoito reais."),
 ("s5c","E agora sobram seis e sessenta por pote."),
 ("s5d","Vendendo trinta potes por semana, são cento e noventa e oito reais no seu bolso, em vez de cento e oito."),
 ("s6","E quando chegar uma encomenda, você coloca a quantidade, a forma de pagamento e a entrega,"),
 (None,"e o app já te dá o valor certo do pedido."),(None,"Sem calculadora, sem chute."),
 ("s7a","E dentro do app você ainda tem três bônus: um vídeo te ensinando a usar do zero,"),
 (None,"mensagens prontas pra responder orçamento no WhatsApp, e um checklist pra nenhuma encomenda sair errada."),
 ("s7b","E se você gosta de usar no computador, também leva a planilha Doce no Lucro, com as mesmas contas."),
 (None,"Além do suporte no WhatsApp pra tirar suas dúvidas."),
 ("s8","Tudo isso vale cento e vinte e quatro reais."),
 (None,"Mas hoje, você leva o app completo, a planilha, os três bônus e o suporte por apenas vinte e sete reais."),
 (None,"Pagamento único, sem mensalidade."),
 ("s9","E se não gostar, você tem sete dias de garantia."),
 (None,"Clica no botão aqui embaixo, garante o seu, e descobre hoje quanto sobra de verdade em cada doce que você vende."),
]
def syl(t): return len(re.findall(r"[aeiouáéíóúâêôãõà]+", t.lower()))

out = subprocess.run([FF,"-hide_banner","-i",NARR,"-af","silencedetect=noise=-30dB:d=0.12","-f","null","-"],capture_output=True,text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
total = en[-1] if en else 115.38
P = [(a,b) for a,b in zip(st,en) if b < total-0.5]  # pausas internas
S = [syl(t) for _,t in F]; n, m = len(F), len(P)
rate = sum(S) / (total - sum(b-a for a,b in P))
INF = float("inf")
# dp[i][j]: frase i termina na pausa j
dp = [[INF]*m for _ in range(n)]; bk = [[-1]*m for _ in range(n)]
for j in range(m): dp[0][j] = (P[j][0] - S[0]/rate)**2
for i in range(1, n-1):
    for j in range(i, m):
        for k in range(i-1, j):
            if dp[i-1][k] == INF: continue
            c = dp[i-1][k] + (P[j][0]-P[k][1] - S[i]/rate)**2
            if c < dp[i][j]: dp[i][j], bk[i][j] = c, k
best, j = INF, -1
for k in range(m):
    c = dp[n-2][k] + (total - P[k][1] - S[n-1]/rate)**2 if dp[n-2][k] < INF else INF
    if c < best: best, j = c, k
ends = [0]*(n-1)
for i in range(n-2, -1, -1): ends[i] = j; j = bk[i][j]
start = [0.0] + [P[e][1] for e in ends]
T = [{"tela": tela, "inicio": round(start[i] - (0.1 if i else 0), 2), "fala": t} for i,(tela,t) in enumerate(F) if tela]
json.dump({"total": round(total,2), "telas": T}, open(os.path.join(HERE,"tempos.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
for x in T: print(f'{x["inicio"]:7.2f}  {x["tela"]:4}  {x["fala"][:60]}')
