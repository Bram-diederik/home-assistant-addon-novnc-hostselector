#!/usr/bin/with-contenv bashio

CONFIG_FILE="/share/vnc_target.txt"

# Zorg dat er een default is
if [ ! -f "$CONFIG_FILE" ]; then
    echo -n "192.168.5.82:5903" > "$CONFIG_FILE"
fi

# Functie om de target schoon uit te lezen (zonder \n of spaties)
get_target() {
    sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' "$CONFIG_FILE"
}

CURRENT_TARGET=$(get_target)
bashio::log.info "Initial connection to: [${CURRENT_TARGET}]"

# Start de eerste bridge op de achtergrond
/usr/bin/websockify --web /usr/share/novnc 8080 "${CURRENT_TARGET}" &
BRIDGE_PID=$!

# English: Main loop to watch for file changes
while true; do
    sleep 2
    NEW_TARGET=$(get_target)

    # Vergelijk de inhoud
    if [ "$NEW_TARGET" != "$CURRENT_TARGET" ]; then
        bashio::log.info "Change detected! New target: [${NEW_TARGET}]"

        # Stop de oude bridge
        kill $BRIDGE_PID
        wait $BRIDGE_PID 2>/dev/null

        # Update variabelen en start de nieuwe bridge
        CURRENT_TARGET=$NEW_TARGET
        bashio::log.info "Restarting bridge for new target..."
        /usr/bin/websockify --web /usr/share/novnc 8080 "${CURRENT_TARGET}" &
        BRIDGE_PID=$!
    fi
done
