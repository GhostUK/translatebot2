import discord
from discord.ext import commands
import urllib.request
import urllib.parse
import json
import os

# ============================
# НАЛАШТУВАННЯ БОТА
# ============================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "MTQ3NDg0MTI4MDU3OTEwOTAwNg.Gd5WVP.Zdoa54KWYaLrxIrPsT7iij_Mgi2U981AOKpzU0")
# ============================

LANGUAGES = {
    "🇬🇧 English":    "en",
    "🇺🇦 Українська": "uk",
    "🇰🇷 한국어":       "ko",
    "🇩🇪 Deutsch":    "de",
    "🇹🇭 ภาษาไทย":    "th",
    "🇮🇩 Indonesia":  "id",
    "🇹🇷 Türkçe":     "tr",
    "🇪🇪 Eesti":      "et",
}

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


def translate_text(text: str, target_lang: str) -> str:
    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = urllib.parse.urlencode({
            "client": "gtx",
            "sl": "auto",
            "tl": target_lang,
            "dt": "t",
            "q": text
        })
        full_url = f"{url}?{params}"
        req = urllib.request.Request(full_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode("utf-8"))
            translated = "".join(part[0] for part in result[0] if part[0])
            return translated
    except Exception as e:
        return f"Помилка перекладу: {e}"


class LanguageSelectView(discord.ui.View):
    """Кнопки мов — видимі всім. При натисканні у того хто натиснув кнопки зникають і з'являється переклад."""

    def __init__(self, original_text: str):
        super().__init__(timeout=None)
        self.original_text = original_text

        for label, lang_code in LANGUAGES.items():
            button = discord.ui.Button(
                label=label,
                style=discord.ButtonStyle.secondary,
            )
            button.callback = self.make_callback(lang_code, label)
            self.add_item(button)

    def make_callback(self, lang_code: str, label: str):
        original = self.original_text

        async def callback(interaction: discord.Interaction):
            await interaction.response.defer(ephemeral=True)
            translated = translate_text(original, lang_code)

            embed = discord.Embed(
                title=f"🌐 Переклад → {label}",
                description=translated,
                color=discord.Color.blue()
            )
            preview = original[:100] + ("..." if len(original) > 100 else "")
            embed.set_footer(text=f"Оригінал: {preview}")

            # Відправляємо переклад — тільки тому хто натиснув, кнопки зникають
            await interaction.followup.send(embed=embed, ephemeral=True)

        return callback


@bot.event
async def on_ready():
    print(f"✅ Бот запущений як {bot.user}")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    if not message.content.strip():
        await bot.process_commands(message)
        return

    # Одразу показуємо кнопки з мовами під повідомленням
    view = LanguageSelectView(original_text=message.content)
    await message.reply(view=view, mention_author=False)

    await bot.process_commands(message)


bot.run(BOT_TOKEN)
