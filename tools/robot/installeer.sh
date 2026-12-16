#!/usr/bin/env bash
# Installeert de artikelrobot in ~/artikelrobot. Raakt niets anders op de server aan.
# Draaien:  bash <(curl -fsSL https://raw.githubusercontent.com/mdl86/proudkids-artikelen/main/tools/robot/installeer.sh)
# Mag vaker gedraaid worden; wat al klaar is wordt overgeslagen.
set -e
MAP="$HOME/artikelrobot"
SITES="proudkids:mdl86/proudkids-artikelen energieverstand:mdl86/energieverstand-artikelen welkvakantiepark:mdl86/welkvakantiepark-artikelen"
mkdir -p "$MAP/logs" && cd "$MAP"

command -v git >/dev/null || { echo "Git ontbreekt. Eerst: sudo apt install -y git"; exit 1; }
if [ ! -x venv/bin/python ]; then
  python3 -m venv venv 2>/dev/null || { echo "Eerst: sudo apt install -y python3-venv"; exit 1; }
fi
venv/bin/pip install -q --upgrade anthropic requests trafilatura google-auth pypdf

if [ ! -f .env ]; then
  read -rs -p "Plak je Anthropic API-sleutel en druk Enter: " A; echo
  read -rs -p "Plak je Pexels API-sleutel (of alleen Enter om over te slaan): " P; echo
  printf 'ANTHROPIC_API_KEY=%s\nPEXELS_API_KEY=%s\n' "$A" "$P" > .env
  chmod 600 .env
  echo "Sleutels opgeslagen."
fi
if ! grep -q '^PIXABAY_API_KEY=.' .env; then
  read -rs -p "Plak je Pixabay API-sleutel voor foto's (pixabay.com/api/docs, of alleen Enter om over te slaan): " X; echo
  if [ -n "$X" ]; then sed -i '/^PIXABAY_API_KEY=/d' .env; echo "PIXABAY_API_KEY=$X" >> .env; echo "Pixabay-sleutel opgeslagen."; fi
fi

if ! grep -q '^ANTHROPIC_API_KEY_WELKVAKANTIEPARK=.' .env; then
  read -rs -p "Plak de Anthropic API-sleutel voor welkvakantiepark (of alleen Enter om de algemene te gebruiken): " W; echo
  if [ -n "$W" ]; then sed -i '/^ANTHROPIC_API_KEY_WELKVAKANTIEPARK=/d' .env; echo "ANTHROPIC_API_KEY_WELKVAKANTIEPARK=$W" >> .env; echo "Sleutel voor welkvakantiepark opgeslagen."; fi
fi

for s in $SITES; do
  naam="${s%%:*}"; repo="${s#*:}"
  sleutel="$MAP/deploykey"; [ "$naam" = proudkids ] || sleutel="$MAP/deploykey-$naam"
  [ -f "$sleutel" ] || ssh-keygen -t ed25519 -N "" -f "$sleutel" -C "artikelrobot-$naam" -q
  ssh_cmd="ssh -i $sleutel -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
  if [ ! -d "$naam/.git" ]; then
    if ! GIT_SSH_COMMAND="$ssh_cmd" git clone -q "git@github.com:$repo.git" "$naam" 2>/dev/null; then
      echo
      echo "GitHub kent de sleutel voor $naam nog niet. Zet onderstaande regel bij $repo"
      echo "onder Settings > Deploy keys > Add deploy key, vink 'Allow write access' aan,"
      echo "en draai dit script daarna nog een keer:"
      echo
      cat "$sleutel.pub"
      exit 0
    fi
  fi
  git -C "$naam" config core.sshCommand "$ssh_cmd"
  git -C "$naam" config user.name "Redactie"
  git -C "$naam" config user.email "noreply@${naam}.nl"
  git -C "$naam" pull -q --rebase origin main || true
done

# Privé-map voor het weekoverzicht (verdiensten horen niet in de openbare mappen).
RAPPORT_REPO="mdl86/sites-rapport"
sleutel="$MAP/deploykey-rapport"
[ -f "$sleutel" ] || ssh-keygen -t ed25519 -N "" -f "$sleutel" -C "artikelrobot-rapport" -q
ssh_cmd="ssh -i $sleutel -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
if [ ! -d rapport/.git ]; then
  if ! GIT_SSH_COMMAND="$ssh_cmd" git clone -q "git@github.com:$RAPPORT_REPO.git" rapport 2>/dev/null; then
    echo
    echo "Voor het weekoverzicht: zet onderstaande regel bij $RAPPORT_REPO (privé)"
    echo "onder Settings > Deploy keys > Add deploy key, vink 'Allow write access' aan,"
    echo "en draai dit script daarna nog een keer. De rest werkt ook zonder."
    echo
    cat "$sleutel.pub"
    echo
  fi
fi
if [ -d rapport/.git ]; then
  git -C rapport config core.sshCommand "$ssh_cmd"
  git -C rapport config user.name "Redactie"
  git -C rapport config user.email "noreply@proudkids.nl"
fi

cat > draai.sh <<'EOS'
#!/usr/bin/env bash
# draai.sh <site> <nieuw|herzien> [extra opties]
MAP="$HOME/artikelrobot"; cd "$MAP/$1" || exit 1
set -a; . "$MAP/.env"; set +a
eigen="ANTHROPIC_API_KEY_$(echo "$1" | tr a-z A-Z)"; [ -n "${!eigen}" ] && export ANTHROPIC_API_KEY="${!eigen}"
git pull -q --rebase origin main
if [ "$2" = parken ]; then
  "$MAP/venv/bin/python" tools/robot/parken.py nakijken "${@:3}" 2>&1 | tee -a "$MAP/logs/$1.log"
else
  "$MAP/venv/bin/python" tools/robot/robot.py "${@:2}" 2>&1 | tee -a "$MAP/logs/$1.log"
fi
EOS
chmod +x draai.sh

# Planning (servertijd UTC): ma/wo/vr een nieuw artikel, di/do/za/zo een herziening, zo bijwerken (artikelen ouder dan 90 dagen),
# ma/wo/vr 12:22 een nieuw artikel voor welkvakantiepark, elke dag om 10:41 drie parken van welkvakantiepark nakijken, elke nacht om 4:43 de goedgekeurde Daisycon-campagnes en banners ophalen, maandag 6:13 het weekoverzicht (privé).
( crontab -l 2>/dev/null | grep -v artikelrobot || true
  echo "7 11 * * 1,3,5 $MAP/draai.sh proudkids nieuw >/dev/null 2>&1 # artikelrobot"
  echo "37 11 * * 0,2,4,6 $MAP/draai.sh proudkids herzien >/dev/null 2>&1 # artikelrobot"
  echo "22 11 * * 1,3,5 $MAP/draai.sh energieverstand nieuw >/dev/null 2>&1 # artikelrobot"
  echo "52 11 * * 0 $MAP/draai.sh proudkids bijwerken >/dev/null 2>&1 # artikelrobot"
  echo "7 12 * * 0 $MAP/draai.sh energieverstand bijwerken >/dev/null 2>&1 # artikelrobot"
  echo "41 10 * * * $MAP/draai.sh welkvakantiepark parken >/dev/null 2>&1 # artikelrobot"
  echo "22 12 * * 1,3,5 $MAP/draai.sh welkvakantiepark nieuw >/dev/null 2>&1 # artikelrobot"
  echo "43 4 * * * $MAP/venv/bin/python $MAP/proudkids/tools/robot/daisycon.py bijwerken >/dev/null 2>&1 # artikelrobot"
  echo "13 6 * * 1 $MAP/venv/bin/python $MAP/proudkids/tools/robot/daisycon.py rapport >/dev/null 2>&1 # artikelrobot"
) | crontab -

echo
echo "Planning:"; crontab -l | grep artikelrobot

if [ ! -f "$MAP/daisycon-tokens.json" ]; then
  echo
  echo "Nu Daisycon koppelen."
  "$MAP/venv/bin/python" "$MAP/proudkids/tools/robot/daisycon.py" koppel || echo "Daisycon koppelen lukte niet; draai dit script later nog een keer."
fi
echo "Klaar."
