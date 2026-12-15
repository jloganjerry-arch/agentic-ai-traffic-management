/*
 * Autonomous Multi-Agent Intelligent Traffic Control System
 * ESP32 Hardware Firmware (Stage 3 Synchronized Release - 6-Phase SUMO Sync + Watchdog + Correlated ACK)
 *
 * Hardware Board: ESP32 Dev Module (12 LEDs: R/Y/G x 4 Approaches)
 * Protocol: MQTT over WiFi (PubSubClient)
 * Unified Stage 3 Topics:
 *   - Subscribe: traffic/signals/control (single authoritative command channel, QoS 1)
 *   - Publish:   traffic/esp32/ack (correlated command_id ACK + digitalRead GPIO verification)
 *                traffic/system/heartbeat (2s periodic heartbeat + MQTT LWT offline notification)
 *
 * Verified 12-Pin GPIO Mapping:
 *   North Approach : RED Pin 25 | YELLOW Pin 26 | GREEN Pin 27
 *   South Approach : RED Pin 32 | YELLOW Pin 33 | GREEN Pin 14
 *   East Approach  : RED Pin 13 | YELLOW Pin 23 | GREEN Pin 22
 *   West Approach  : RED Pin 21 | YELLOW Pin 19 | GREEN Pin 18
 */

#include <WiFi.h>
#include <PubSubClient.h>

// ============================================================================
// Network & MQTT Configuration
// ============================================================================
const char* WIFI_SSID     = "LOGAN JERRY";
const char* WIFI_PASSWORD = "loganjerry";

// Laptop local IP running Mosquitto broker on port 1883
const char* MQTT_BROKER   = "10.208.31.115";
const int   MQTT_PORT     = 1883;
const char* DEVICE_ID     = "ESP32-J1-Master";

// Authoritative Unified Topics (Stage 3)
const char* TOPIC_CONTROL   = "traffic/signals/control";
const char* TOPIC_HEARTBEAT = "traffic/system/heartbeat";
const char* TOPIC_ACK       = "traffic/esp32/ack";
const char* LWT_OFFLINE_MSG = "{\"device_id\":\"ESP32-J1-Master\",\"status\":\"OFFLINE\",\"reason\":\"LWT_DISCONNECT\"}";

// Communication-Loss Watchdog & Keepalive Constants
const unsigned long HEARTBEAT_INTERVAL_MS    = 2000UL;
const unsigned long WATCHDOG_TIMEOUT_MS      = 15000UL;
const unsigned long WATCHDOG_YELLOW_MS       = 3000UL;
const unsigned long RECONNECT_INTERVAL_MS    = 3000UL;

// ============================================================================
// Verified 12-Pin GPIO Assignments
// ============================================================================
const int PIN_NORTH_RED    = 25;
const int PIN_NORTH_YELLOW = 26;
const int PIN_NORTH_GREEN  = 27;

const int PIN_SOUTH_RED    = 32;
const int PIN_SOUTH_YELLOW = 33;
const int PIN_SOUTH_GREEN  = 14;

const int PIN_EAST_RED     = 13;
const int PIN_EAST_YELLOW  = 23;
const int PIN_EAST_GREEN   = 22;

const int PIN_WEST_RED     = 21;
const int PIN_WEST_YELLOW  = 19;
const int PIN_WEST_GREEN   = 18;

// Global State & Timers
WiFiClient espClient;
PubSubClient client(espClient);

unsigned long lastHeartbeatMs      = 0;
unsigned long lastReconnectTryMs   = 0;
unsigned long lastWiFiAttemptMs    = 0;
unsigned long lastValidCommandMs   = 0;
unsigned long watchdogYellowStart  = 0;
bool          hasReceivedCommand   = false;
String        lastProcessedCmdId   = "";

enum SignalPhase {
  PHASE_NS_GREEN,
  PHASE_NS_YELLOW,
  PHASE_EW_GREEN,
  PHASE_EW_YELLOW,
  PHASE_NORTH_GREEN,
  PHASE_NORTH_YELLOW,
  PHASE_EAST_GREEN,
  PHASE_EAST_YELLOW,
  PHASE_SOUTH_GREEN,
  PHASE_SOUTH_YELLOW,
  PHASE_WEST_GREEN,
  PHASE_WEST_YELLOW,
  PHASE_ALL_RED
};

enum WatchdogState {
  WD_NORMAL,
  WD_FAILSAFE_YELLOW,
  WD_FAILSAFE_ALL_RED
};

SignalPhase   currentPhase  = PHASE_ALL_RED;
WatchdogState watchdogState = WD_NORMAL;

const char* phaseToString(SignalPhase p) {
  switch (p) {
    case PHASE_NS_GREEN:     return "NS_GREEN";
    case PHASE_NS_YELLOW:    return "NS_YELLOW";
    case PHASE_EW_GREEN:     return "EW_GREEN";
    case PHASE_EW_YELLOW:    return "EW_YELLOW";
    case PHASE_NORTH_GREEN:  return "NORTH_GREEN";
    case PHASE_NORTH_YELLOW: return "NORTH_YELLOW";
    case PHASE_EAST_GREEN:   return "EAST_GREEN";
    case PHASE_EAST_YELLOW:  return "EAST_YELLOW";
    case PHASE_SOUTH_GREEN:  return "SOUTH_GREEN";
    case PHASE_SOUTH_YELLOW: return "SOUTH_YELLOW";
    case PHASE_WEST_GREEN:   return "WEST_GREEN";
    case PHASE_WEST_YELLOW:  return "WEST_YELLOW";
    default:                 return "ALL_RED";
  }
}

const char* watchdogToString(WatchdogState w) {
  switch (w) {
    case WD_FAILSAFE_YELLOW:  return "FAILSAFE_YELLOW";
    case WD_FAILSAFE_ALL_RED: return "FAILSAFE_ALL_RED";
    default:                  return "NORMAL";
  }
}

// ============================================================================
// Low-Level GPIO Actuation & Verification Helpers
// ============================================================================
void setNorth(bool green, bool yellow, bool red) {
  digitalWrite(PIN_NORTH_GREEN,  green  ? HIGH : LOW);
  digitalWrite(PIN_NORTH_YELLOW, yellow ? HIGH : LOW);
  digitalWrite(PIN_NORTH_RED,    red    ? HIGH : LOW);
}

void setSouth(bool green, bool yellow, bool red) {
  digitalWrite(PIN_SOUTH_GREEN,  green  ? HIGH : LOW);
  digitalWrite(PIN_SOUTH_YELLOW, yellow ? HIGH : LOW);
  digitalWrite(PIN_SOUTH_RED,    red    ? HIGH : LOW);
}

void setEast(bool green, bool yellow, bool red) {
  digitalWrite(PIN_EAST_GREEN,  green  ? HIGH : LOW);
  digitalWrite(PIN_EAST_YELLOW, yellow ? HIGH : LOW);
  digitalWrite(PIN_EAST_RED,    red    ? HIGH : LOW);
}

void setWest(bool green, bool yellow, bool red) {
  digitalWrite(PIN_WEST_GREEN,  green  ? HIGH : LOW);
  digitalWrite(PIN_WEST_YELLOW, yellow ? HIGH : LOW);
  digitalWrite(PIN_WEST_RED,    red    ? HIGH : LOW);
}

void setAllRed() {
  setNorth(false, false, true);
  setSouth(false, false, true);
  setEast(false, false, true);
  setWest(false, false, true);
  currentPhase = PHASE_ALL_RED;
  Serial.println("[SIGNAL] ALL_RED engaged across all 4 approaches");
}

void setNorthSouthPhase(bool green, bool yellow, bool red) {
  setNorth(green, yellow, red);
  setSouth(green, yellow, red);
  setEast(false, false, true);
  setWest(false, false, true);
}

void setEastWestPhase(bool green, bool yellow, bool red) {
  setEast(green, yellow, red);
  setWest(green, yellow, red);
  setNorth(false, false, true);
  setSouth(false, false, true);
}

bool checkSingleApproachIntegrity(int pinG, int pinY, int pinR) {
  int g = digitalRead(pinG) == HIGH ? 1 : 0;
  int y = digitalRead(pinY) == HIGH ? 1 : 0;
  int r = digitalRead(pinR) == HIGH ? 1 : 0;
  return (g + y + r) == 1;
}

// Reads all 12 output GPIO pins to verify physical pin state & mutual exclusion
bool verifyAndEnforceGpioFailsafe() {
  bool nsGreenActive = (digitalRead(PIN_NORTH_GREEN) == HIGH || digitalRead(PIN_SOUTH_GREEN) == HIGH);
  bool ewGreenActive = (digitalRead(PIN_EAST_GREEN) == HIGH || digitalRead(PIN_WEST_GREEN) == HIGH);

  bool singleOk = checkSingleApproachIntegrity(PIN_NORTH_GREEN, PIN_NORTH_YELLOW, PIN_NORTH_RED) &&
                  checkSingleApproachIntegrity(PIN_SOUTH_GREEN, PIN_SOUTH_YELLOW, PIN_SOUTH_RED) &&
                  checkSingleApproachIntegrity(PIN_EAST_GREEN,  PIN_EAST_YELLOW,  PIN_EAST_RED)  &&
                  checkSingleApproachIntegrity(PIN_WEST_GREEN,  PIN_WEST_YELLOW,  PIN_WEST_RED);

  if ((nsGreenActive && ewGreenActive) || !singleOk) {
    setAllRed();
    Serial.println("[HARDWARE FAILSAFE] Invalid or conflicting GPIO output state detected! Tripped to ALL_RED.");
    return false;
  }
  return true;
}

String buildGpioJson() {
  char buf[256];
  snprintf(
    buf, sizeof(buf),
    "{\"north\":{\"green\":%d,\"yellow\":%d,\"red\":%d},"
    "\"south\":{\"green\":%d,\"yellow\":%d,\"red\":%d},"
    "\"east\":{\"green\":%d,\"yellow\":%d,\"red\":%d},"
    "\"west\":{\"green\":%d,\"yellow\":%d,\"red\":%d}}",
    digitalRead(PIN_NORTH_GREEN) == HIGH ? 1 : 0,
    digitalRead(PIN_NORTH_YELLOW) == HIGH ? 1 : 0,
    digitalRead(PIN_NORTH_RED) == HIGH ? 1 : 0,
    digitalRead(PIN_SOUTH_GREEN) == HIGH ? 1 : 0,
    digitalRead(PIN_SOUTH_YELLOW) == HIGH ? 1 : 0,
    digitalRead(PIN_SOUTH_RED) == HIGH ? 1 : 0,
    digitalRead(PIN_EAST_GREEN) == HIGH ? 1 : 0,
    digitalRead(PIN_EAST_YELLOW) == HIGH ? 1 : 0,
    digitalRead(PIN_EAST_RED) == HIGH ? 1 : 0,
    digitalRead(PIN_WEST_GREEN) == HIGH ? 1 : 0,
    digitalRead(PIN_WEST_YELLOW) == HIGH ? 1 : 0,
    digitalRead(PIN_WEST_RED) == HIGH ? 1 : 0
  );
  return String(buf);
}

void setupPins() {
  pinMode(PIN_NORTH_RED, OUTPUT);
  pinMode(PIN_NORTH_YELLOW, OUTPUT);
  pinMode(PIN_NORTH_GREEN, OUTPUT);

  pinMode(PIN_SOUTH_RED, OUTPUT);
  pinMode(PIN_SOUTH_YELLOW, OUTPUT);
  pinMode(PIN_SOUTH_GREEN, OUTPUT);

  pinMode(PIN_EAST_RED, OUTPUT);
  pinMode(PIN_EAST_YELLOW, OUTPUT);
  pinMode(PIN_EAST_GREEN, OUTPUT);

  pinMode(PIN_WEST_RED, OUTPUT);
  pinMode(PIN_WEST_YELLOW, OUTPUT);
  pinMode(PIN_WEST_GREEN, OUTPUT);

  // Boot into safe ALL_RED until authoritative MQTT control frame arrives
  setAllRed();
  Serial.println("[HARDWARE] 12 GPIOs initialized safely to ALL_RED");
}

void applyApproachState(const char* dir, String st) {
  st.trim();
  st.toUpperCase();
  bool g = (st == "GREEN");
  bool y = (st == "YELLOW");
  bool r = (!g && !y);

  if (strcmp(dir, "North") == 0) setNorth(g, y, r);
  else if (strcmp(dir, "South") == 0) setSouth(g, y, r);
  else if (strcmp(dir, "East") == 0) setEast(g, y, r);
  else if (strcmp(dir, "West") == 0) setWest(g, y, r);
}

void updatePhaseEnumFromStates(const String& nSt, const String& sSt, const String& eSt, const String& wSt, const String& phaseVal) {
  String p = phaseVal;
  p.trim();
  p.toUpperCase();
  if (p == "NS_GREEN") { currentPhase = PHASE_NS_GREEN; return; }
  if (p == "NS_YELLOW") { currentPhase = PHASE_NS_YELLOW; return; }
  if (p == "EW_GREEN" || p == "WE_GREEN") { currentPhase = PHASE_EW_GREEN; return; }
  if (p == "EW_YELLOW" || p == "WE_YELLOW") { currentPhase = PHASE_EW_YELLOW; return; }
  if (p == "ALL_RED") { currentPhase = PHASE_ALL_RED; return; }

  if (nSt == "GREEN" && sSt == "GREEN") currentPhase = PHASE_NS_GREEN;
  else if (nSt == "YELLOW" && sSt == "YELLOW") currentPhase = PHASE_NS_YELLOW;
  else if (eSt == "GREEN" && wSt == "GREEN") currentPhase = PHASE_EW_GREEN;
  else if (eSt == "YELLOW" && wSt == "YELLOW") currentPhase = PHASE_EW_YELLOW;
  else currentPhase = PHASE_ALL_RED;
}

bool applySignalStateTransition(String cmd) {
  cmd.trim();
  cmd.toUpperCase();

  if (cmd == "NS_GREEN" || cmd == "NS GREEN") {
    setNorthSouthPhase(true, false, false);
    currentPhase = PHASE_NS_GREEN;
  } else if (cmd == "NS_YELLOW" || cmd == "NS YELLOW") {
    setNorthSouthPhase(false, true, false);
    currentPhase = PHASE_NS_YELLOW;
  } else if (cmd == "EW_GREEN" || cmd == "EW GREEN" || cmd == "WE_GREEN" || cmd == "WE GREEN") {
    setEastWestPhase(true, false, false);
    currentPhase = PHASE_EW_GREEN;
  } else if (cmd == "EW_YELLOW" || cmd == "EW YELLOW" || cmd == "WE_YELLOW" || cmd == "WE YELLOW") {
    setEastWestPhase(false, true, false);
    currentPhase = PHASE_EW_YELLOW;
  } else if (cmd == "ALL_RED" || cmd == "ALL RED") {
    setAllRed();
  } else if (cmd == "NORTH_GREEN") {
    setNorth(true, false, false); setSouth(false, false, true); setEast(false, false, true); setWest(false, false, true);
    currentPhase = PHASE_NORTH_GREEN;
  } else if (cmd == "NORTH_YELLOW") {
    setNorth(false, true, false); setSouth(false, false, true); setEast(false, false, true); setWest(false, false, true);
    currentPhase = PHASE_NORTH_YELLOW;
  } else if (cmd == "EAST_GREEN") {
    setNorth(false, false, true); setSouth(false, false, true); setEast(true, false, false); setWest(false, false, true);
    currentPhase = PHASE_EAST_GREEN;
  } else if (cmd == "EAST_YELLOW") {
    setNorth(false, false, true); setSouth(false, false, true); setEast(false, true, false); setWest(false, false, true);
    currentPhase = PHASE_EAST_YELLOW;
  } else if (cmd == "SOUTH_GREEN") {
    setNorth(false, false, true); setSouth(true, false, false); setEast(false, false, true); setWest(false, false, true);
    currentPhase = PHASE_SOUTH_GREEN;
  } else if (cmd == "SOUTH_YELLOW") {
    setNorth(false, false, true); setSouth(false, true, false); setEast(false, false, true); setWest(false, false, true);
    currentPhase = PHASE_SOUTH_YELLOW;
  } else if (cmd == "WEST_GREEN") {
    setNorth(false, false, true); setSouth(false, false, true); setEast(false, false, true); setWest(true, false, false);
    currentPhase = PHASE_WEST_GREEN;
  } else if (cmd == "WEST_YELLOW") {
    setNorth(false, false, true); setSouth(false, false, true); setEast(false, false, true); setWest(false, true, false);
    currentPhase = PHASE_WEST_YELLOW;
  } else {
    setAllRed();
    return false;
  }

  return verifyAndEnforceGpioFailsafe();
}

void sendAcknowledgement(const String& commandId, const String& decisionId, int durationSec, bool gpioOk) {
  if (!client.connected()) return;

  String gpioJson = buildGpioJson();
  char ackBuffer[640];
  snprintf(
    ackBuffer, sizeof(ackBuffer),
    "{\"event\":\"COMMAND_ACK\",\"command_id\":\"%s\",\"decision_id\":\"%s\","
    "\"status\":\"%s\",\"applied_phase\":\"%s\",\"applied_green_time\":%d,"
    "\"gpio_verified\":%s,\"gpio_states\":%s,\"watchdog_state\":\"%s\",\"uptime_ms\":%lu}",
    commandId.c_str(),
    decisionId.c_str(),
    gpioOk ? "EXECUTED" : "FAILSAFE_TRIPPED",
    phaseToString(currentPhase),
    durationSec,
    gpioOk ? "true" : "false",
    gpioJson.c_str(),
    watchdogToString(watchdogState),
    millis()
  );
  client.publish(TOPIC_ACK, ackBuffer);
  Serial.print("[MQTT ACK] Sent correlated ACK for command_id=");
  Serial.println(commandId);
}

// JSON field parser without external dependencies
String extractJsonValue(const String& json, const String& key) {
  int keyIndex = json.indexOf("\"" + key + "\"");
  if (keyIndex == -1) return "";

  int colonIndex = json.indexOf(":", keyIndex);
  if (colonIndex == -1) return "";

  int valStart = colonIndex + 1;
  while (valStart < (int)json.length() && (json[valStart] == ' ' || json[valStart] == '\"')) {
    valStart++;
  }

  int valEnd = valStart;
  while (valEnd < (int)json.length() && json[valEnd] != '\"' && json[valEnd] != ',' && json[valEnd] != '}') {
    valEnd++;
  }

  return json.substring(valStart, valEnd);
}

void mqttCallback(char* topic, byte* payload, unsigned int length) {
  char message[768];
  if (length >= sizeof(message)) length = sizeof(message) - 1;
  memcpy(message, payload, length);
  message[length] = '\0';

  String rawMsg = String(message);
  rawMsg.trim();
  if (!rawMsg.startsWith("{")) {
    Serial.println("[MQTT IGNORE] Non-JSON message ignored on authoritative control topic.");
    return;
  }

  String commandId  = extractJsonValue(rawMsg, "command_id");
  String decisionId = extractJsonValue(rawMsg, "decision_id");
  if (commandId == "") commandId = "CMD-MISSING";
  if (decisionId == "") decisionId = "DEC-UNKNOWN";

  // Refresh communication watchdog timer upon valid control message
  lastValidCommandMs = millis();
  hasReceivedCommand = true;
  watchdogState      = WD_NORMAL;

  // Deduplicate exact repeat command_id delivery while still acknowledging cleanly
  bool isDuplicate = (commandId == lastProcessedCmdId && commandId != "CMD-MISSING");
  lastProcessedCmdId = commandId;

  String northVal = extractJsonValue(rawMsg, "north");
  String southVal = extractJsonValue(rawMsg, "south");
  String eastVal  = extractJsonValue(rawMsg, "east");
  String westVal  = extractJsonValue(rawMsg, "west");
  String phaseVal = extractJsonValue(rawMsg, "phase");
  String durStr   = extractJsonValue(rawMsg, "duration_sec");
  if (durStr == "") durStr = extractJsonValue(rawMsg, "duration_seconds");
  int durationSec = durStr != "" ? durStr.toInt() : 30;

  bool gpioOk = false;
  if (!isDuplicate) {
    if (northVal != "" && southVal != "" && eastVal != "" && westVal != "") {
      applyApproachState("North", northVal);
      applyApproachState("South", southVal);
      applyApproachState("East",  eastVal);
      applyApproachState("West",  westVal);
      updatePhaseEnumFromStates(northVal, southVal, eastVal, westVal, phaseVal);
      gpioOk = verifyAndEnforceGpioFailsafe();
    } else if (phaseVal != "") {
      gpioOk = applySignalStateTransition(phaseVal);
    }
  } else {
    gpioOk = verifyAndEnforceGpioFailsafe();
  }

  sendAcknowledgement(commandId, decisionId, durationSec, gpioOk);
}

// ============================================================================
// Non-Blocking Watchdog & Connectivity Managers
// ============================================================================
void updateCommunicationWatchdog() {
  if (!hasReceivedCommand) {
    return; // Safe ALL_RED holds since boot until first valid control command
  }

  unsigned long now = millis();
  unsigned long silenceMs = now - lastValidCommandMs;

  if (watchdogState == WD_NORMAL && silenceMs > WATCHDOG_TIMEOUT_MS) {
    // Communication lost: transition any active GREEN through mandatory 3s YELLOW first
    if (currentPhase == PHASE_NS_GREEN) {
      setNorthSouthPhase(false, true, false);
      currentPhase = PHASE_NS_YELLOW;
      watchdogState = WD_FAILSAFE_YELLOW;
      watchdogYellowStart = now;
      Serial.println("[WATCHDOG] MQTT timeout! Transitioning NS_GREEN -> 3s NS_YELLOW -> ALL_RED.");
    } else if (currentPhase == PHASE_EW_GREEN) {
      setEastWestPhase(false, true, false);
      currentPhase = PHASE_EW_YELLOW;
      watchdogState = WD_FAILSAFE_YELLOW;
      watchdogYellowStart = now;
      Serial.println("[WATCHDOG] MQTT timeout! Transitioning EW_GREEN -> 3s EW_YELLOW -> ALL_RED.");
    } else if (currentPhase == PHASE_NS_YELLOW || currentPhase == PHASE_EW_YELLOW) {
      watchdogState = WD_FAILSAFE_YELLOW;
      watchdogYellowStart = now;
      Serial.println("[WATCHDOG] MQTT timeout during YELLOW! Finishing clearance -> ALL_RED.");
    } else {
      setAllRed();
      watchdogState = WD_FAILSAFE_ALL_RED;
      Serial.println("[WATCHDOG] MQTT timeout! Latched ALL_RED failsafe.");
    }
    verifyAndEnforceGpioFailsafe();
  } else if (watchdogState == WD_FAILSAFE_YELLOW && (now - watchdogYellowStart >= WATCHDOG_YELLOW_MS)) {
    setAllRed();
    watchdogState = WD_FAILSAFE_ALL_RED;
    Serial.println("[WATCHDOG] Yellow clearance finished -> Latched safe ALL_RED failsafe.");
  }
}

void ensureWiFiNonBlocking() {
  if (WiFi.status() == WL_CONNECTED) return;

  unsigned long now = millis();
  if (now - lastWiFiAttemptMs >= RECONNECT_INTERVAL_MS) {
    lastWiFiAttemptMs = now;
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    Serial.println("[WIFI] Attempting non-blocking connection...");
  }
}

void ensureMQTTNonBlocking() {
  if (WiFi.status() != WL_CONNECTED || client.connected()) return;

  unsigned long now = millis();
  if (now - lastReconnectTryMs >= RECONNECT_INTERVAL_MS) {
    lastReconnectTryMs = now;
    String clientId = String(DEVICE_ID) + "-" + String(random(0xffff), HEX);

    // Connect with LWT offline notification on TOPIC_HEARTBEAT
    if (client.connect(clientId.c_str(), nullptr, nullptr, TOPIC_HEARTBEAT, 1, false, LWT_OFFLINE_MSG)) {
      Serial.println("[MQTT] Connected to Mosquitto with LWT. Subscribing to traffic/signals/control");
      client.subscribe(TOPIC_CONTROL, 1);
    } else {
      Serial.print("[MQTT] Connect failed rc=");
      Serial.println(client.state());
    }
  }
}

void sendHeartbeat() {
  if (!client.connected()) return;
  unsigned long now = millis();
  if (now - lastHeartbeatMs >= HEARTBEAT_INTERVAL_MS) {
    lastHeartbeatMs = now;
    String gpioJson = buildGpioJson();
    char hbBuffer[512];
    snprintf(
      hbBuffer, sizeof(hbBuffer),
      "{\"event\":\"HEARTBEAT\",\"device_id\":\"%s\",\"status\":\"ONLINE\","
      "\"rssi\":%d,\"uptime_s\":%lu,\"current_phase\":\"%s\",\"watchdog_state\":\"%s\",\"gpio_states\":%s}",
      DEVICE_ID,
      WiFi.RSSI(),
      now / 1000UL,
      phaseToString(currentPhase),
      watchdogToString(watchdogState),
      gpioJson.c_str()
    );
    client.publish(TOPIC_HEARTBEAT, hbBuffer);
  }
}

void setup() {
  Serial.begin(115200);
  delay(250);
  Serial.println("\n=== Autonomous Traffic Control ESP32 Firmware (Stage 3) Starting ===");
  setupPins();
  client.setServer(MQTT_BROKER, MQTT_PORT);
  client.setBufferSize(1024);
  client.setCallback(mqttCallback);
  ensureWiFiNonBlocking();
}

void loop() {
  ensureWiFiNonBlocking();
  ensureMQTTNonBlocking();
  if (client.connected()) {
    client.loop();
  }
  updateCommunicationWatchdog();
  sendHeartbeat();
}
