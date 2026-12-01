#include <Arduino.h>

#define BUFFER_SIZE 512
#define BUFFER_MASK (BUFFER_SIZE - 1)
#define CHUNK_SIZE  256

volatile byte bufferAudio[BUFFER_SIZE];
volatile uint16_t head = 0;
volatile uint16_t tail = 0;

uint16_t faltamReceber = 0;

void setup() {
  // Configura D2 a D9 como saída
  for (byte pino = 2; pino <= 9; pino++) {
    pinMode(pino, OUTPUT);
  }

  // Inicia USB nativa (o valor de baud rate é ignorado pelo ATmega32U4)
  Serial.begin(250000);
  while (!Serial) {
    ; // Aguarda o script Python abrir a porta serial
  }

  // Configura Timer1 para 8.000 Hz (Modo CTC, 16 MHz)
  noInterrupts();
  TCCR1A = 0;
  TCCR1B = 0;
  TCNT1  = 0;

  // OCR1A = (16.000.000 / 8.000) - 1 = 1999
  // Dica: para testar em 16 kHz, mude OCR1A para 999 (e converta o áudio com -ar 16000)
  OCR1A = 1999;
  TCCR1B |= (1 << WGM12);
  TCCR1B |= (1 << CS10);
  TIMSK1 |= (1 << OCIE1A);
  interrupts();
}

ISR(TIMER1_COMPA_vect) {
  byte amostra = 128; // Silêncio (2,5V)

  if (head != tail) {
    amostra = bufferAudio[tail];
    tail = (tail + 1) & BUFFER_MASK;
  }

  // Mapeamento direto para os 4 registradores do ATmega32U4 (D2 a D9)
  // PORTD: D2(PD1), D3(PD0), D4(PD4), D6(PD7) -> máscara de preservação: 0x6C
  PORTD = (PORTD & 0x6C) |
          ((amostra & 0x01) << 1) |
          ((amostra & 0x02) >> 1) |
          ((amostra & 0x04) << 2) |
          ((amostra & 0x10) << 3);

  // PORTC: D5(PC6) -> máscara: 0xBF
  PORTC = (PORTC & 0xBF) | ((amostra & 0x08) << 3);

  // PORTE: D7(PE6) -> máscara: 0xBF
  PORTE = (PORTE & 0xBF) | ((amostra & 0x20) << 1);

  // PORTB: D8(PB4), D9(PB5) -> máscara: 0xCF
  PORTB = (PORTB & 0xCF) | ((amostra & 0xC0) >> 2);
}

void loop() {
  while (Serial.available() > 0) {
    uint16_t proximoHead = (head + 1) & BUFFER_MASK;
    if (proximoHead != tail) {
      bufferAudio[head] = Serial.read();
      head = proximoHead;
      if (faltamReceber > 0) {
        faltamReceber--;
      }
    } else {
      break;
    }
  }

  if (faltamReceber == 0) {
    uint16_t ocupado = (head - tail) & BUFFER_MASK;
    uint16_t livre = (BUFFER_SIZE - 1) - ocupado;

    if (livre >= CHUNK_SIZE) {
      faltamReceber = CHUNK_SIZE;
      Serial.write('R');
    }
  }
}