#include <SPI.h>
#include <MFRC522.h>
#include <LiquidCrystal_I2C.h>

// =====================================================
// PIN CONFIGURATION
// =====================================================

#define SS_PIN 10
#define RST_PIN 9

#define RED_LED   5
#define GREEN_LED 6
#define BLUE_LED  7

const int Buzzer = 8;


// =====================================================
// OBJECTS
// =====================================================

LiquidCrystal_I2C lcd(0x27, 16, 2);

MFRC522 mfrc522(
  SS_PIN,
  RST_PIN
);


// =====================================================
// LED FUNCTIONS
// =====================================================

void BlueLED() {

  digitalWrite(
    RED_LED,
    LOW
  );

  digitalWrite(
    GREEN_LED,
    LOW
  );

  digitalWrite(
    BLUE_LED,
    HIGH
  );
}


void GreenLED() {

  digitalWrite(
    RED_LED,
    LOW
  );

  digitalWrite(
    GREEN_LED,
    HIGH
  );

  digitalWrite(
    BLUE_LED,
    LOW
  );
}


void RedLED() {

  digitalWrite(
    RED_LED,
    HIGH
  );

  digitalWrite(
    GREEN_LED,
    LOW
  );

  digitalWrite(
    BLUE_LED,
    LOW
  );
}


// =====================================================
// BUZZER
// =====================================================

void playBuzzerTone(
  int frequencyHz,
  int durationMs
) {

  long delayUs =
    1000000L /
    (frequencyHz * 2L);

  long numCycles =
    ((long)frequencyHz *
     (long)durationMs)
    / 1000L;

  for (
    long i = 0;
    i < numCycles;
    i++
  ) {

    digitalWrite(
      Buzzer,
      HIGH
    );

    delayMicroseconds(
      delayUs
    );

    digitalWrite(
      Buzzer,
      LOW
    );

    delayMicroseconds(
      delayUs
    );
  }
}


// =====================================================
// SUCCESS BEEP
// =====================================================

void shortBeep() {

  playBuzzerTone(
    2200,
    300
  );
}

// =====================================================
// ERROR BEEP
// =====================================================

void errorBeep() {

  playBuzzerTone(
    1800,
    350
  );

  delay(80);

  playBuzzerTone(
    1800,
    350
  );
}


// =====================================================
// READY SCREEN
// =====================================================

void showReadyScreen() {

  BlueLED();

  lcd.clear();

  lcd.setCursor(
    0,
    0
  );

  lcd.print(
    "Scan Your Card"
  );

  lcd.setCursor(
    0,
    1
  );

  lcd.print(
    "Ready..."
  );
}


// =====================================================
// SETUP
// =====================================================

void setup() {

  Serial.begin(9600);

  SPI.begin();

  mfrc522.PCD_Init();


  pinMode(
    Buzzer,
    OUTPUT
  );

  pinMode(
    RED_LED,
    OUTPUT
  );

  pinMode(
    GREEN_LED,
    OUTPUT
  );

  pinMode(
    BLUE_LED,
    OUTPUT
  );


  lcd.init();

  lcd.backlight();

  showReadyScreen();
}


// =====================================================
// MAIN LOOP
// =====================================================

void loop() {

  // Wait for new RFID card
  if (
    !mfrc522.PICC_IsNewCardPresent()
  ) {
    return;
  }


  // Read RFID
  if (
    !mfrc522.PICC_ReadCardSerial()
  ) {
    return;
  }


  // ===================================================
  // CONVERT UID TO STRING
  // Example:
  // BA 9D 17 07
  // ===================================================

  String uidStr = "";


  for (
    byte i = 0;
    i < mfrc522.uid.size;
    i++
  ) {

    if (
      mfrc522.uid.uidByte[i]
      < 0x10
    ) {
      uidStr += "0";
    }


    uidStr += String(
      mfrc522.uid.uidByte[i],
      HEX
    );


    if (
      i <
      mfrc522.uid.size - 1
    ) {
      uidStr += " ";
    }
  }


  uidStr.toUpperCase();


  // ===================================================
  // SEND TO PYTHON
  // ===================================================

  Serial.println(
    "UID:" + uidStr
  );


  // ===================================================
  // WAIT FOR PYTHON RESPONSE
  // ===================================================

  unsigned long startWait =
    millis();


  while (
    !Serial.available()
    &&
    millis() - startWait < 3000
  ) {
    // wait maximum 3 seconds
  }


  // ===================================================
  // RESPONSE RECEIVED
  // ===================================================

  if (Serial.available()) {

    String response =
      Serial.readStringUntil('\n');

    response.trim();


    // =================================================
    // PRESENT
    // =================================================

    if (
      response.startsWith("OK:")
    ) {

      String studentNum =
        response.substring(3);


      GreenLED();

      lcd.clear();

      lcd.setCursor(
        0,
        0
      );

      lcd.print(
        studentNum
      );

      lcd.setCursor(
        0,
        1
      );

      lcd.print(
        "Present!"
      );


      shortBeep();

      delay(1500);
    }


    // =================================================
    // LATE
    // =================================================

    else if (
      response == "LATE"
    ) {

      RedLED();

      lcd.clear();

      lcd.setCursor(
        0,
        0
      );

      lcd.print(
        "Late!"
      );

      lcd.setCursor(
        0,
        1
      );

      lcd.print(
        "Attendance Late"
      );


      errorBeep();

      delay(1500);
    }


    // =================================================
    // SAME PRESENT CARD READ AGAIN
    // =================================================

    else if (
      response ==
      "DUPLICATE_PRESENT"
    ) {

      RedLED();

      lcd.clear();

      lcd.setCursor(
        0,
        0
      );

      lcd.print(
        "Already Scanned"
      );

      lcd.setCursor(
        0,
        1
      );

      lcd.print(
        "Status: Present"
      );


      errorBeep();

      delay(1500);
    }


    // =================================================
    // SAME LATE CARD READ AGAIN
    // =================================================

    else if (
      response ==
      "DUPLICATE_LATE"
    ) {

      RedLED();

      lcd.clear();

      lcd.setCursor(
        0,
        0
      );

      lcd.print(
        "Already Scanned"
      );

      lcd.setCursor(
        0,
        1
      );

      lcd.print(
        "Status: Late"
      );


      errorBeep();

      delay(1500);
    }


    // =================================================
    // ABSENT RECORD
    // =================================================

    else if (
      response ==
      "DUPLICATE_ABSENT"
    ) {

      RedLED();

      lcd.clear();

      lcd.setCursor(
        0,
        0
      );

      lcd.print(
        "Already Closed"
      );

      lcd.setCursor(
        0,
        1
      );

      lcd.print(
        "Status: Absent"
      );


      errorBeep();

      delay(1500);
    }


    // =================================================
    // UNKNOWN CARD
    // =================================================

    else if (
      response ==
      "NOT_FOUND"
    ) {

      RedLED();

      lcd.clear();

      lcd.setCursor(
        0,
        0
      );

      lcd.print(
        "Unknown Card!"
      );

      lcd.setCursor(
        0,
        1
      );

      lcd.print(
        "Not in class"
      );


      errorBeep();

      delay(1500);
    }


    // =================================================
    // OTHER ERROR
    // =================================================

    else {

      RedLED();

      lcd.clear();

      lcd.setCursor(
        0,
        0
      );

      lcd.print(
        "System Error"
      );

      lcd.setCursor(
        0,
        1
      );

      lcd.print(
        "Try Again"
      );


      errorBeep();

      delay(1500);
    }
  }


  // ===================================================
  // PYTHON DID NOT RESPOND
  // ===================================================

  else {

    RedLED();

    lcd.clear();

    lcd.setCursor(
      0,
      0
    );

    lcd.print(
      "Session End.."
    );

    lcd.setCursor(
      0,
      1
    );

    lcd.print(
      "Class Finish!"
    );


    errorBeep();

    delay(1500);
  }


  // ===================================================
  // FINISH RFID TRANSACTION
  // ===================================================

  mfrc522.PICC_HaltA();

  mfrc522.PCD_StopCrypto1();


  // Return to ready screen
  showReadyScreen();
}
