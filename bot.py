import discord
from discord.ext import commands
import random
import asyncio
import time
import os
from dotenv import load_dotenv
load_dotenv()

#  CONFIGURACIÓN DEL BOT

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print("Bot conectado como:", bot.user)


#  INICIO DE RONDA

@bot.command()
async def reflejos(ctx):
    await ctx.send(
        "Escribe **listo** para comenzar. \n"
        "Puedes detener el juego en cualquier momento escribiendo **detener**."
    )

    # Esperar "listo"
    def check_listo(m):
        return m.channel == ctx.channel and m.content.lower().strip() == "listo"

    await bot.wait_for("message", check=check_listo)

    await ctx.send("¡Comenzando rondas de reflejos!")

    # CHECK para detectar "detener"
    def check_detener(m):
        return m.channel == ctx.channel and m.content.lower().strip() == "detener"

    # Bucle de rondas infinitas
    while True:
        # Si llega un mensaje "detener", parar
        try:
            # Espera mensaje pero SIN bloquear el juego
            detener_task = asyncio.create_task(bot.wait_for("message", check=check_detener))

            # Generar modo y jugar una ronda
            modos_disponibles = ["STOP", "CONTRA", "NUMERO", "PALABRA_RAPIDA", "ORDEN_INVERTIDA"]
            modo_elegido = random.choice(modos_disponibles)

            await ctx.send("Modo elegido: **" + modo_elegido + "**")

            if modo_elegido == "STOP":
                await jugar_stop(ctx)
            elif modo_elegido == "CONTRA":
                await jugar_contra(ctx)
            elif modo_elegido == "NUMERO":
                await jugar_numero(ctx)
            elif modo_elegido == "PALABRA_RAPIDA":
                await jugar_palabra_rapida(ctx)
            elif modo_elegido == "ORDEN_INVERTIDA":
                await jugar_orden_invertida(ctx)

            # Revisar si ya se escribió "detener"
            if detener_task.done():
                await ctx.send("Juego detenido. ¡Gracias por jugar!")
                return

        except Exception as e:
            print("Error:", e)
            await ctx.send("Ocurrió un error, deteniendo el juego.")
            return


#  MODO 1: STOP

async def jugar_stop(ctx):
    await ctx.send("Modo STOP: Cuando aparezca la palabra STOP, escríbela lo más rápido posible.")

    tiempo_espera = random.uniform(2, 6)
    await asyncio.sleep(tiempo_espera)

    await ctx.send("STOP")

    inicio = time.time()

    def check(m):
        return (
            m.channel == ctx.channel and
            m.author != ctx.bot.user and
            m.content.strip().upper() == "STOP"
        )

    try:
        await ctx.bot.wait_for("message", check=check, timeout=5)
        final = time.time()

        tiempo = round(final - inicio, 3)
        await ctx.send(f"Tiempo de reacción: **{tiempo} segundos.**")

    except asyncio.TimeoutError:
        await ctx.send("Se acabó el tiempo. Nadie respondió STOP.")


#  MODO 2: CONTRA (palabra prohibida)

async def jugar_contra(ctx):
    palabras = ["rojo", "verde", "noche", "coche", "lapiz",
                "plata", "fuego", "sombra", "cable", "arena"]

    palabra_prohibida = random.choice(palabras)

    await ctx.send("Modo CONTRA: No debes escribir la palabra prohibida.")
    await ctx.send("Palabra prohibida: " + palabra_prohibida)
    await ctx.send("Responde con cualquier otra palabra. Tiempo límite: 3 segundos.")

    def check(m):
        return m.channel == ctx.channel

    try:
        mensaje = await bot.wait_for("message", check=check, timeout=3)
        usuario = mensaje.content.strip().lower()

        if usuario == palabra_prohibida:
            await ctx.send("Fallaste. Usaste la palabra prohibida.")
        else:
            await ctx.send("Correcto. No usaste la palabra prohibida.")

    except asyncio.TimeoutError:
        await ctx.send("Tiempo agotado. No hubo respuesta.")


#  MODO 3: NUMERO

async def jugar_numero(ctx):
    num_gen = random.randint(1000, 9999)
    await ctx.send("Modo NUMERO: Debes escribir este número exactamente:")
    await ctx.send(str(num_gen))

    def check(m):
        return m.channel == ctx.channel and m.content.strip() == str(num_gen)

    try:
        inicio = time.time()
        await bot.wait_for("message", check=check, timeout=6)
        final = time.time()
        tiempo = round(final - inicio, 3)
        await ctx.send("Correcto. Tiempo de reacción: " + str(tiempo) + " segundos.")

    except asyncio.TimeoutError:
        await ctx.send("Tiempo agotado. No se recibió la respuesta correcta.")


#  MODO 4: PALABRA_RAPIDA

async def jugar_palabra_rapida(ctx):
    palabras = ["limite", "trueno", "campo", "velo", "grieta",
                "vapor", "frente", "torre", "punto", "cadena"]

    objetivo = random.choice(palabras)

    await ctx.send("Modo PALABRA_RAPIDA: Escribe esta palabra exactamente:")
    await ctx.send(objetivo)

    inicio = time.time()

    def check(m):
        return m.channel == ctx.channel and m.content.strip().lower() == objetivo

    try:
        await bot.wait_for("message", check=check, timeout=6)
        final = time.time()
        tiempo = round(final - inicio, 3)

        await ctx.send("Correcto. Tiempo de reacción: " + str(tiempo) + " segundos.")

    except asyncio.TimeoutError:
        await ctx.send("Tiempo agotado. No hubo respuesta.")


#  MODO 5: ORDEN_INVERTIDA

async def jugar_orden_invertida(ctx):
    palabras = ["cortar", "mesa", "salto", "puerta", "carga",
                "rastro", "puente", "nave", "corona", "pista"]

    palabra = random.choice(palabras)
    invertida = palabra[::-1]

    await ctx.send("Modo ORDEN_INVERTIDA: Escribe la siguiente palabra al revés:")
    await ctx.send(palabra)

    def check(m):
        return m.channel == ctx.channel and m.content.strip().lower() == invertida

    try:
        inicio = time.time()
        await bot.wait_for("message", check=check, timeout=7)
        final = time.time()

        tiempo = round(final - inicio, 3)
        await ctx.send("Correcto. Tiempo de reacción: " + str(tiempo) + " segundos.")

    except asyncio.TimeoutError:
        await ctx.send("Fallaste. No escribiste la palabra a tiempo.")


#  bot.run
token = os.getenv("dt")
bot.run(token)
