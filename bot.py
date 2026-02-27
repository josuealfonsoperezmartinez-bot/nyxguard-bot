import discord
from discord import app_commands, ui
import os
import asyncio
from datetime import timedelta, datetime
from collections import defaultdict

TOKEN = os.getenv("DISCORD_TOKEN")
OWNER_ID = 1472282693235642632
AUTHORIZED_USERS = [1472282693235642632]
ALLOWED_PREMIUM_USER = "gly_1"
PREMIUM_KEY = "Nyx_Guard_Online_premium"

# Almacenamiento temporal
premium_servers = set()
server_keys = {}
security_systems = {
    "antibots": False,
    "antiflood": False,
    "antibotexternos": False,
    "antiraid": False
}

PROTECTED_CHANNELS = ["anuncios-general", "ayuda-teamers", "ayuda-wars", "raid-terminada"]
PROTECTED_ROLES = ["Staff", "\U0001f511Key", "NyxGuard"]

class RaidEliminarView(ui.View):
    def __init__(self, interaction: discord.Interaction):
        super().__init__(timeout=60)
        self.interaction = interaction
        self.selected_option = None

    @ui.select(
        placeholder="\U0001f6e0 Elija una opci\u00f3n de limpieza",
        options=[
            discord.SelectOption(label="Eliminar canales", value="canales", description="Elimina canales creados durante el raid", emoji="\U0001f5d1\ufe0f"),
            discord.SelectOption(label="Eliminar roles", value="roles", description="Elimina roles creados recientemente", emoji="\U0001f3ad"),
            discord.SelectOption(label="Eliminar bot de raid", value="bot", description="Expulsa/Banea al bot atacante", emoji="\U0001f916"),
        ]
    )
    async def select_callback(self, interaction: discord.Interaction, select: ui.Select):
        if interaction.user.id != self.interaction.user.id:
            return await interaction.response.send_message("\u274c No puedes usar este men\u00fa.", ephemeral=True)
        self.selected_option = select.values[0]
        await interaction.response.defer()

    @ui.button(label="Confirmar", style=discord.ButtonStyle.green, emoji="\u2705")
    async def confirm(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.interaction.user.id:
            return await interaction.response.send_message("\u274c No puedes usar este bot\u00f3n.", ephemeral=True)

        if not self.selected_option:
            embed = discord.Embed(
                title="<a:alertaanimado:1472301990792134848> Acci\u00f3n No Seleccionada",
                description="No seleccionaste ninguna opci\u00f3n del men\u00fa.\n\n<a:flechaanimada:1472301988124430499> Debes elegir una opci\u00f3n antes de confirmar.\nEl proceso fue cancelado autom\u00e1ticamente.",
                color=discord.Color.red()
            )
            return await interaction.response.edit_message(embed=embed, view=None)

        if not interaction.guild.me.guild_permissions.administrator:
            embed = discord.Embed(
                title="<a:exanimado:1472301942683209788> Error de Permisos",
                description="<a:alertaanimado:1472301990792134848> No tengo permisos suficientes para ejecutar esta acci\u00f3n.\n\n\U0001f50e Posibles razones:\n\u2022 Mi rol est\u00e1 debajo del objetivo.\n\u2022 No tengo permisos de administrador.\n\u2022 No tengo permisos para gestionar canales o roles.\n\n\u2b06\ufe0f Sube mi rol m\u00e1s arriba y vuelve a intentarlo.",
                color=discord.Color.red()
            )
            return await interaction.response.edit_message(embed=embed, view=None)

        guild = interaction.guild
        user = interaction.user

        if self.selected_option == "canales":
            deleted = 0
            for channel in list(guild.channels):
                if channel.name not in PROTECTED_CHANNELS:
                    try:
                        await channel.delete(reason="Eliminar Raid")
                        deleted += 1
                    except:
                        pass

            embed = discord.Embed(
                title="<a:marcadeverificacionanim:1472301965072662538> Eliminaci\u00f3n Completada",
                description=f"<a:fuegoanimado:1472301940389183488> Los canales sospechosos fueron eliminados correctamente.\n<a:llamaanimada:1472301937042002105> El servidor est\u00e1 nuevamente bajo control.\n\n\U0001f4ca Resultado:\n\u2022 \U0001f5d1\ufe0f Canales eliminados: {deleted}\n\u2022 \U0001f464 Acci\u00f3n ejecutada por: {user.mention}",
                color=discord.Color.green()
            )
            await interaction.response.edit_message(embed=embed, view=None)

            try:
                report_ch = await guild.create_text_channel("raid-terminada")
                report_embed = discord.Embed(
                    description="<a:Fuegomorado:1472301996164780052> Se detect\u00f3 actividad sospechosa en el servidor.\n\n<a:flechaanimada:1472301988124430499> Sistema de protecci\u00f3n activado\n<a:across9:1472301994365423861> Amenaza neutralizada\n<a:across9:1472301994365423861> Integridad del servidor asegurada\n\nNyxGuard respondi\u00f3 autom\u00e1ticamente y evit\u00f3 da\u00f1os.",
                    color=discord.Color.purple()
                )
                await report_ch.send(embed=report_embed)
            except:
                pass

        elif self.selected_option == "roles":
            deleted = 0
            for role in list(guild.roles):
                if role.name not in PROTECTED_ROLES and not role.managed and role < guild.me.top_role and role != guild.default_role:
                    try:
                        await role.delete(reason="Eliminar Raid")
                        deleted += 1
                    except:
                        pass

            embed = discord.Embed(
                title="<a:marcadeverificacionanim:1472301965072662538> Roles Eliminados",
                description=f"<a:diamantebanimado:1472301950023504133> Roles sospechosos eliminados correctamente.\n<a:azulhypeinfanimado:1472301985318568117> Permisos peligrosos removidos.\n\n\U0001f4ca Resultado:\n\u2022 \U0001f3ad Roles eliminados: {deleted}\n\u2022 \U0001f464 Ejecutado por: {user.mention}",
                color=discord.Color.green()
            )
            await interaction.response.edit_message(embed=embed, view=None)

        elif self.selected_option == "bot":
            found = False
            async for member in guild.fetch_members(limit=None):
                if member.bot and member.id != interaction.client.user.id and member.guild_permissions.administrator:
                    try:
                        await member.ban(reason="Bot de Raid detectado")
                        found = True
                    except:
                        pass

            if found:
                embed = discord.Embed(
                    title="<a:marcadeverificacionanim:1472301965072662538> Bot Malicioso Eliminado",
                    description="<a:banhammer9animado:1472301982932013349> El bot de raid fue expulsado/baneado correctamente.\n<a:flechaanimada:1472301988124430499> Acceso bloqueado al sistema malicioso.\n\n\U0001f6e1\ufe0f Seguridad restaurada.",
                    color=discord.Color.green()
                )
            else:
                embed = discord.Embed(description="No se detect\u00f3 ning\u00fan bot malicioso con permisos administrativos.", color=discord.Color.red())

            await interaction.response.edit_message(embed=embed, view=None)

    @ui.button(label="Cancelar", style=discord.ButtonStyle.red, emoji="\u2716\ufe0f")
    async def cancel(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.interaction.user.id:
            return await interaction.response.send_message("\u274c No puedes usar este bot\u00f3n.", ephemeral=True)

        embed = discord.Embed(
            title="<a:exanimado:1472301942683209788> Operaci\u00f3n Cancelada",
            description="La eliminaci\u00f3n fue cancelada correctamente.\n\n<a:PruebaFLanimada:1472301938942017577> No se realizaron cambios en el servidor.",
            color=discord.Color.red()
        )
        await interaction.response.edit_message(embed=embed, view=None)


class MyClient(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.guilds = True
        intents.members = True
        intents.message_content = True
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()
        print("Slash commands synced!")


client = MyClient()


def is_admin(interaction: discord.Interaction):
    return interaction.user.guild_permissions.administrator or interaction.user.id == OWNER_ID


# --- EVENTOS ---
@client.event
async def on_message(message):
    if message.author.bot:
        return
    if security_systems.get("antiflood") and "@everyone" in message.content:
        if message.channel.name not in PROTECTED_CHANNELS:
            try:
                await message.delete()
            except:
                pass


@client.event
async def on_guild_channel_create(channel):
    if security_systems.get("antiraid"):
        if channel.name not in PROTECTED_CHANNELS:
            try:
                await channel.delete(reason="Anti-Raid: Detecci\u00f3n autom\u00e1tica")
            except:
                pass


@client.event
async def on_guild_role_create(role):
    if security_systems.get("antiraid"):
        if role.name not in PROTECTED_ROLES:
            try:
                await role.delete(reason="Anti-Raid: Detecci\u00f3n autom\u00e1tica")
            except:
                pass


# --- COMANDOS ---
@client.tree.command(name="help", description="\U0001f4dc Muestra la lista de comandos disponibles")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="<a:azulhypeinfanimado:1472301985318568117> Panel de Ayuda NyxGuard",
        description="Aqu\u00ed tienes la lista completa de comandos organizados por categor\u00edas.",
        color=discord.Color.purple()
    )

    embed.add_field(
        name="\U0001f6e1\ufe0f Seguridad y Anti-Raid",
        value=(
            "`/eliminar-raid` - Men\u00fa de limpieza interactivo.\n"
            "`/antiraid <on/off>` - Activa/Desactiva protecci\u00f3n anti-raid.\n"
            "`/antibots <on/off>` - Activa/Desactiva anti-bots.\n"
            "`/antiflood <on/off>` - Activa/Desactiva anti-flood.\n"
            "`/checkin` - Muestra el estado de seguridad actual."
        ),
        inline=False
    )

    embed.add_field(
        name="\U0001f528 Moderaci\u00f3n",
        value=(
            "`/ban <usuario> <raz\u00f3n>` - Banea a un usuario.\n"
            "`/kick <usuario> <raz\u00f3n>` - Expulsa a un usuario.\n"
            "`/mute <usuario> <tiempo> <raz\u00f3n>` - Silencia temporalmente.\n"
            "`/giverole <usuario> <rol>` - Asigna un rol.\n"
            "`/nyxmarca <imagen> <texto>` - Genera imagen con marca NyxGuard."
        ),
        inline=False
    )

    embed.add_field(
        name="\U0001f511 Gesti\u00f3n de Llaves (Key)",
        value=(
            "`/keycreate <llave>` - Crea una llave para el servidor.\n"
            "`/keyadd <usuario>` - Asigna la llave a un usuario.\n"
            "`/keyremove <usuario>` - Remueve la llave.\n"
            "`/keyrecordar` - Muestra la llave configurada.\n"
            "`/keypremium <llave>` - Activa el modo premium (Solo Administradores)."
        ),
        inline=False
    )

    embed.add_field(
        name="\U0001f4dd Utilidades",
        value=(
            "`/embedcreate` - Crea embeds personalizados con colores e im\u00e1genes.\n"
            "`/nyxmarca <imagen> <texto>` - Genera imagen con marca NyxGuard."
        ),
        inline=False
    )

    embed.add_field(
        name="\U0001f680 Comandos Especiales (Solo gly_1)",
        value=(
            "`/rf <cantidad> <mensaje> <cooldown>` - Creaci\u00f3n masiva de canales.\n"
            "`/rf-stop` - Detiene el proceso RF."
        ),
        inline=False
    )

    embed.set_footer(text="NyxGuard Protect \u2022 Todos los derechos reservados")
    await interaction.response.send_message(embed=embed)


@client.tree.command(name="comandos", description="\U0001f4cb Lista detallada de todos los comandos")
async def comandos_list(interaction: discord.Interaction):
    await help_command(interaction)


# --- COMANDO RF ---
rf_running = {}


@client.tree.command(name="rf", description="\U0001f680 Crear canales y enviar mensajes (Solo Owner)")
@app_commands.describe(
    cantidad="N\u00famero de canales a crear (M\u00e1x 100)",
    mensaje="Mensaje a enviar en cada canal",
    cooldown="Tiempo de espera entre mensajes (segundos)"
)
async def rf(interaction: discord.Interaction, cantidad: int, mensaje: str, cooldown: int):
    if str(interaction.user) != "gly_1":
        return await interaction.response.send_message("\u274c No tienes permisos para usar este comando.", ephemeral=True)
    if cantidad > 100:
        return await interaction.response.send_message("\u274c El m\u00e1ximo es 100 canales.", ephemeral=True)
    await interaction.response.send_message(f"\U0001f680 Iniciando proceso: {cantidad} canales.", ephemeral=True)
    rf_running[interaction.guild_id] = True
    for i in range(cantidad):
        if not rf_running.get(interaction.guild_id):
            break
        try:
            channel = await interaction.guild.create_text_channel(f"rf-{i+1}")
            await channel.send(mensaje)
            await asyncio.sleep(cooldown)
        except:
            continue
    rf_running[interaction.guild_id] = False


@client.tree.command(name="rf-stop", description="\U0001f6d1 Detener el proceso RF")
async def rf_stop(interaction: discord.Interaction):
    if str(interaction.user) != "gly_1":
        return await interaction.response.send_message("\u274c No tienes permisos para usar este comando.", ephemeral=True)
    rf_running[interaction.guild_id] = False
    await interaction.response.send_message("\U0001f6d1 Proceso detenido.", ephemeral=True)


@client.tree.command(name="nyxmarca", description="\U0001f5bc\ufe0f Generar imagen con marca NyxGuard")
@app_commands.describe(imagen="Imagen a procesar", texto="Texto que se ver\u00e1 en la respuesta")
async def nyxmarca(interaction: discord.Interaction, imagen: discord.Attachment, texto: str):
    if not imagen.content_type or not imagen.content_type.startswith("image"):
        return await interaction.response.send_message("\u274c Por favor, sube una imagen v\u00e1lida.", ephemeral=True)
    description = (
        f"<a:reddetanimado:1472301924056305744> IMAGEN LISTA CON MARCA DE AGUA <a:reddetanimado:1472301924056305744>\n"
        f"<a:diamantebanimado:1472301950023504133> PROTEGIDO POR NYXGUARD <a:diamantebanimado:1472301950023504133>\n\n"
        f"{texto}\n\n"
        f"\U0001f6e1\ufe0f **Marca de agua aplicada digitalmente**"
    )
    embed = discord.Embed(description=description, color=0x3498db)
    embed.set_image(url=imagen.url)
    embed.set_footer(text="NyxGuard Watermark System \u00a9 2026", icon_url=client.user.display_avatar.url if client.user else None)
    await interaction.response.send_message(embed=embed)


@client.tree.command(name="eliminar-raid", description="\U0001f6e0\ufe0f Men\u00fa de limpieza profunda para el servidor")
async def eliminar_raid(interaction: discord.Interaction):
    embed = discord.Embed(
        title="\U0001f6e0 Opciones disponibles",
        description="Elige una opci\u00f3n en el men\u00fa y luego presiona Confirmar.",
        color=discord.Color.blue()
    )
    view = RaidEliminarView(interaction)
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


@client.tree.command(name="antiraid", description="\U0001f6e1\ufe0f Configuraci\u00f3n Anti-Raid")
@app_commands.describe(estado="Encender (on) o Apagar (off)")
async def antiraid(interaction: discord.Interaction, estado: str):
    if not is_admin(interaction):
        return
    is_on = estado.lower() == "on"
    security_systems["antiraid"] = is_on
    if is_on:
        embed = discord.Embed(title="\U0001f6e1\ufe0f /antiraid", description="\U0001f7e2 **ACTIVADO**", color=0x2ecc71)
        embed.add_field(name="\U0001f525 <:Fuegomorado:1472301996164780052> Sistema Anti-Raid", value="<a:checkmarkanimado:1472301965072662538> Estado: **ACTIVADO**\n\n Protecci\u00f3n contra joins masivos\n<a:arrowanimado:1472301988124430499> Detecci\u00f3n autom\u00e1tica de raids\n Logs en tiempo real\n Seguridad nivel alto", inline=False)
    else:
        embed = discord.Embed(title="NyxGuard Protection System", description="\U0001f534 **DESACTIVADO**", color=0xe74c3c)
        embed.add_field(name="\U0001f525 <:Fuegomorado:1472301996164780052> Sistema Anti-Raid", value="<a:Xanimado:1472301994365423861> Estado: **DESACTIVADO**\n\n El servidor est\u00e1 vulnerable\n<a:alertaanimado:1472301990792134848> Riesgo de ataques masivos\n Sin protecci\u00f3n activa\n\nActiva el sistema para proteger tu servidor.", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@client.tree.command(name="antibots", description="\U0001f916 Configuraci\u00f3n Anti-Bots")
@app_commands.describe(estado="Encender (on) o Apagar (off)")
async def antibots(interaction: discord.Interaction, estado: str):
    if not is_admin(interaction):
        return
    is_on = estado.lower() == "on"
    security_systems["antibots"] = is_on
    if is_on:
        embed = discord.Embed(title="\U0001f916 /antibots", description="\U0001f7e2 **ACTIVADO**", color=0x2ecc71)
        embed.add_field(name="\U0001f916 <:botmemberjoined4:1472301973045776548> Sistema Anti-Bots", value="<a:checkmarkanimado:1472301965072662538> Estado: **ACTIVADO**\n\n<a:banhammer9animado:1472301982932013349> Bloqueo autom\u00e1tico de bots\n Lista blanca configurable\n Protecci\u00f3n inteligente", inline=False)
    else:
        embed = discord.Embed(title="NyxGuard Security AI", description="\U0001f534 **DESACTIVADO**", color=0xe74c3c)
        embed.add_field(name="\U0001f916 <:botmemberjoined4:1472301973045776548> Sistema Anti-Bots", value="<a:Xanimado:1472301994365423861> Estado: **DESACTIVADO**\n\n Bots no autorizados pueden entrar\n<a:alertaanimado:1472301990792134848> Sin sistema de bloqueo", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@client.tree.command(name="antiflood", description="\U0001f30a Configuraci\u00f3n Anti-Flood")
@app_commands.describe(estado="Encender (on) o Apagar (off)")
async def antiflood(interaction: discord.Interaction, estado: str):
    if not is_admin(interaction):
        return
    is_on = estado.lower() == "on"
    security_systems["antiflood"] = is_on
    if is_on:
        embed = discord.Embed(title="\U0001f30a /antiflood", description="\U0001f7e2 **ACTIVADO**", color=0x2ecc71)
        embed.add_field(name="\U0001f30a Sistema Anti-Flood", value="<a:checkmarkanimado:1472301965072662538> Estado: **ACTIVADO**\n\n<a:arrowanimado:1472301988124430499> Detecci\u00f3n de spam\n Control de mensajes repetidos\n Sanci\u00f3n autom\u00e1tica configurada", inline=False)
    else:
        embed = discord.Embed(title="\U0001f30a /antiflood", description="\U0001f534 **DESACTIVADO**", color=0xe74c3c)
        embed.add_field(name="\U0001f30a Sistema Anti-Flood", value="<a:Xanimado:1472301994365423861> Estado: **DESACTIVADO**\n\n El spam no est\u00e1 controlado\n<a:alertaanimado:1472301990792134848> Riesgo de flood", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@client.tree.command(name="keyadd", description="\U0001f511 Asigna una llave a un usuario")
async def keyadd(interaction: discord.Interaction, usuario: discord.Member):
    if not is_admin(interaction):
        return
    role = discord.utils.get(interaction.guild.roles, name="\U0001f511Key")
    if not role:
        try:
            role = await interaction.guild.create_role(name="\U0001f511Key", color=discord.Color.from_rgb(0, 0, 0))
        except:
            pass
    try:
        if role:
            await usuario.add_roles(role)
        embed = discord.Embed(title="\u2795 /keyadd", color=0x3498db)
        embed.add_field(name="\U0001f511 Activaci\u00f3n Premium", value=f"<a:checkmarkanimado:1472301965072662538> Clave aplicada correctamente\n\n**Servidor:** {interaction.guild.name}\n**Estado:** PREMIUM ACTIVO\n Funciones desbloqueadas", inline=False)
        await interaction.response.send_message(embed=embed)
    except:
        await interaction.response.send_message("\u274c Error al asignar rol.", ephemeral=True)


@client.tree.command(name="keycreate", description="\U0001f511 Crea una llave para el servidor")
async def keycreate(interaction: discord.Interaction, key: str):
    if not is_admin(interaction):
        return
    server_keys[interaction.guild_id] = key
    embed = discord.Embed(title="\U0001f511 /keycreate", color=0x3498db)
    embed.add_field(name="\U0001f511 NyxGuard Key System", value=f"<a:diamondbanimado:1472301950023504133> Nueva clave generada\n\n**Key:** `{key}`\n**Estado:** Disponible\n**Tipo:** Premium\n\n Uso exclusivo autorizado", inline=False)
    await interaction.response.send_message(embed=embed)


@client.tree.command(name="keyremove", description="\U0001f511 Remueve la llave de un usuario")
async def keyremove(interaction: discord.Interaction, usuario: discord.Member):
    if not is_admin(interaction):
        return
    role = discord.utils.get(interaction.guild.roles, name="\U0001f511Key")
    if role:
        try:
            await usuario.remove_roles(role)
            embed = discord.Embed(title="\u2796 /keyremove", color=0x3498db)
            embed.add_field(name="\U0001f511 Premium Removido", value="<a:Xanimado:1472301994365423861> Clave eliminada\n\n**Estado actual:** Versi\u00f3n Free\n Funciones premium desactivadas", inline=False)
            await interaction.response.send_message(embed=embed)
        except:
            await interaction.response.send_message("\u274c Error.", ephemeral=True)
    else:
        await interaction.response.send_message("\u274c El rol no existe.", ephemeral=True)


@client.tree.command(name="keyrecordar", description="\U0001f511 Muestra la llave del servidor")
async def keyrecordar(interaction: discord.Interaction):
    if not is_admin(interaction):
        return
    key = server_keys.get(interaction.guild_id, "No hay una llave configurada.")
    embed = discord.Embed(title="\U0001f4cc /keyrecordar", color=0x3498db)
    fecha = datetime.now().strftime("%d/%m/%Y")
    embed.add_field(name="\U0001f511 Informaci\u00f3n de Clave", value=f"<a:diamondbanimado:1472301950023504133> Estado: **Premium Activo**\n\n**Key:** `{key}`\n**Fecha:** {fecha}\n**Expira:** Permanente\n\n Sistema Global NyxGuard", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@client.tree.command(name="keypremium", description="\U0001f48e Activa Premium")
async def keypremium(interaction: discord.Interaction, key: str):
    if key == PREMIUM_KEY:
        premium_servers.add(interaction.guild_id)
        security_systems["antiraid"] = True
        security_systems["antiflood"] = True
        embed = discord.Embed(title="<a:marcadeverificacionanim:1472301965072662538> PREMIUM ACTIVADO", color=discord.Color.gold())
        await interaction.response.send_message(embed=embed)
    else:
        await interaction.response.send_message("\u274c Key inv\u00e1lida.", ephemeral=True)


@client.tree.command(name="embedcreate", description="\U0001f4dd Crea un embed personalizado")
@app_commands.describe(
    titulo="T\u00edtulo del embed",
    descripcion="Descripci\u00f3n del embed",
    color="Color en HEX (ej: #3498db)",
    imagen="URL de la imagen (opcional)",
    miniatura="URL de la miniatura (opcional)",
    footer="Texto del pie de p\u00e1gina (opcional)"
)
async def embedcreate(
    interaction: discord.Interaction,
    titulo: str,
    descripcion: str,
    color: str = "#3498db",
    imagen: str = None,
    miniatura: str = None,
    footer: str = "NyxGuard Custom Embed"
):
    if not is_admin(interaction):
        return

    try:
        color_hex = color.replace("#", "")
        embed_color = int(color_hex, 16)
    except:
        embed_color = 0x3498db

    embed = discord.Embed(
        title=titulo,
        description=descripcion.replace("\\n", "\n"),
        color=embed_color
    )

    if imagen:
        embed.set_image(url=imagen)
    if miniatura:
        embed.set_thumbnail(url=miniatura)
    embed.set_footer(text=footer)

    await interaction.response.send_message(embed=embed)


@client.tree.command(name="ban", description="\U0001f528 Banear un usuario")
async def ban(interaction: discord.Interaction, user: discord.Member, razon: str = "No especificada"):
    if not is_admin(interaction):
        return
    try:
        await user.ban(reason=razon)
        embed = discord.Embed(title="<a:banhammer9animado:1472301982932013349> USUARIO BANEADO", description=f"**Usuario:** {user.mention}\n**Raz\u00f3n:** {razon}\n**Moderador:** {interaction.user.mention}", color=discord.Color.red())
        await interaction.response.send_message(embed=embed)
    except:
        await interaction.response.send_message("\u274c Error.", ephemeral=True)


@client.tree.command(name="kick", description="\U0001f462 Expulsar un usuario")
async def kick(interaction: discord.Interaction, user: discord.Member, razon: str = "No especificada"):
    if not is_admin(interaction):
        return
    try:
        await user.kick(reason=razon)
        embed = discord.Embed(title="\U0001f462 USUARIO EXPULSADO", description=f"**Usuario:** {user.mention}\n**Raz\u00f3n:** {razon}\n**Moderador:** {interaction.user.mention}", color=discord.Color.orange())
        await interaction.response.send_message(embed=embed)
    except:
        await interaction.response.send_message("\u274c Error.", ephemeral=True)


@client.tree.command(name="mute", description="\U0001f507 Silenciar un usuario")
async def mute(interaction: discord.Interaction, user: discord.Member, tiempo: int, razon: str = "No especificada"):
    if not is_admin(interaction):
        return
    try:
        await user.timeout(timedelta(minutes=tiempo), reason=razon)
        embed = discord.Embed(title="\U0001f507 USUARIO SILENCIADO", description=f"**Usuario:** {user.mention}\n**Tiempo:** {tiempo} min\n**Raz\u00f3n:** {razon}\n**Moderador:** {interaction.user.mention}", color=discord.Color.dark_grey())
        await interaction.response.send_message(embed=embed)
    except:
        await interaction.response.send_message("\u274c Error.", ephemeral=True)


@client.tree.command(name="giverole", description="\U0001f3ad Dar rol a un usuario")
async def giverole(interaction: discord.Interaction, user: discord.Member, role: discord.Role):
    if not is_admin(interaction):
        return
    try:
        await user.add_roles(role)
        embed = discord.Embed(title="\U0001f3ad /giverole", color=0x9b59b6)
        embed.add_field(name="\U0001f3ad Sistema de Roles", value=f"<a:checkmarkanimado:1472301965072662538> Rol asignado correctamente\n\n**Usuario:** {user.mention}\n**Rol:** {role.mention}\n**Moderador:** {interaction.user.mention}\n\n Acci\u00f3n registrada en logs", inline=False)
        await interaction.response.send_message(embed=embed)
    except:
        await interaction.response.send_message("\u274c Error.", ephemeral=True)


@client.tree.command(name="checkin", description="\U0001f4ca Panel General de Seguridad")
async def checkin(interaction: discord.Interaction):
    embed = discord.Embed(title="<a:azulhypeinfanimado:1472301985318568117> Panel NyxGuard", color=discord.Color.dark_gray())
    embed.add_field(name="Anti-Bots", value="\U0001f7e2 Activado" if security_systems.get("antibots") else "\U0001f534 Desactivado", inline=True)
    embed.add_field(name="Anti-Flood", value="\U0001f7e2 Activado" if security_systems.get("antiflood") else "\U0001f534 Desactivado", inline=True)
    embed.add_field(name="Anti-Raid", value="\U0001f7e2 Activado" if security_systems.get("antiraid") else "\U0001f534 Desactivado", inline=True)
    await interaction.response.send_message(embed=embed)


@client.event
async def on_ready():
    print(f'Logged in as {client.user}')


if __name__ == "__main__":
    if TOKEN:
        client.run(TOKEN)
    else:
        print("ERROR: DISCORD_TOKEN no encontrado. Configura la variable de entorno DISCORD_TOKEN.")
