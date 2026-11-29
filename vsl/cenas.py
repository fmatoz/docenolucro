"""Estima onde cada cena começa na narração: proporção de palavras + pausa mais próxima."""
import json, re, sys

cenas = [
    "Se você vende bolo no pote a quinze reais, igual à sua concorrente… presta atenção, porque provavelmente você está trabalhando de graça.",
    "A maioria das confeiteiras faz a conta assim: leite condensado, chocolate, creme de leite… dá uns seis e vinte por pote. Então sobram oito e oitenta. Parece ótimo, né?",
    "Só que ninguém conta o pote. A colher. A etiqueta. O gás, a energia. E principalmente o seu tempo, as horas que você passa na cozinha. Quando entra tudo isso, cada pote custa onze e quarenta. E o que sobra pra você cai pra três e sessenta. Menos da metade do que você imaginava.",
    "Foi exatamente isso que aconteceu com essa cliente. Ela fez a conta e descobriu que um dos produtos dela dava três por cento de lucro. Três por cento.",
    "Por isso eu criei o Doce no Lucro, um app direto no seu celular. Você coloca os seus custos uma vez, e ele te mostra quanto cobrar e quanto sobra em cada doce. No mesmo bolo no pote, ele mostra que o preço certo é dezoito reais. E agora sobram seis e sessenta por pote. Vendendo trinta potes por semana, são cento e noventa e oito reais no seu bolso, em vez de cento e oito.",
    "E quando chegar uma encomenda, você coloca a quantidade, a forma de pagamento e a entrega, e o app já te dá o valor certo do pedido. Sem calculadora, sem chute.",
    "E dentro do app você ainda tem três bônus: um vídeo te ensinando a usar do zero, mensagens prontas pra responder orçamento no WhatsApp, e um checklist pra nenhuma encomenda sair errada. E se você gosta de usar no computador, também leva a planilha Doce no Lucro, com as mesmas contas. Além do suporte no WhatsApp pra tirar suas dúvidas.",
    "Tudo isso vale cento e vinte e quatro reais. Mas hoje, você leva o app completo, a planilha, os três bônus e o suporte por apenas vinte e sete reais. Pagamento único, sem mensalidade.",
    "E se não gostar, você tem sete dias de garantia. Clica no botão aqui embaixo, garante o seu, e descobre hoje quanto sobra de verdade em cada doce que você vende.",
]
total, start, end = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
silences = [float(x) for x in sys.argv[4].split(",")]
# peso por palavra + pausa extra em pontuação forte
w = [len(re.findall(r"\w+", c)) + 0.6 * len(re.findall(r"[.?!…]", c)) for c in cenas]
cum, acc = [], 0
for x in w[:-1]:
    acc += x
    cum.append(start + (end - start) * acc / sum(w))
bounds, used = [0.0], set()
for est in cum:
    best = min((s for s in silences if s not in used), key=lambda s: abs(s - est))
    pick = best if abs(best - est) < 2.5 else est
    used.add(pick); bounds.append(round(pick, 2))
bounds.append(total)
print(json.dumps([{"cena": i + 1, "ini": bounds[i], "fim": bounds[i + 1]} for i in range(len(cenas))], ensure_ascii=False))
