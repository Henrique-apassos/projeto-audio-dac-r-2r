import serial

PORTA = '/dev/ttyACM0'  # No Linux costuma ser /dev/ttyACM0; no Windows, COM3, COM4, etc.
BAUD_RATE = 250000      # Ignorado pela USB nativa do Leonardo, mas obrigatório no pyserial
ARQUIVO = 'audio/megalovania-8-bit.raw'
CHUNK_SIZE = 256

# timeout curto para detectar se o Leonardo já estava aguardando dados de uma execução anterior
with serial.Serial(PORTA, BAUD_RATE, timeout=0.5) as ser:
    print(f"Conectado em {PORTA}. Aguardando sincronização com o Leonardo...")

    # Sincronização inicial:
    # Se o Leonardo acabou de ligar, ele envia 'R' imediatamente.
    # Se já estava ligado de um teste anterior esperando um bloco, enviamos silêncio para destravá-lo.
    while ser.read(1) != b'R':
        ser.write(bytes([128] * CHUNK_SIZE))

    print(f"Transmitindo {ARQUIVO}...")
    with open(ARQUIVO, 'rb') as f:
        primeiro_bloco = True

        while True:
            bloco = f.read(CHUNK_SIZE)
            if not bloco:
                break

            # Completa o último bloco com silêncio (128 = 2,5V) se for menor que 256 bytes
            if len(bloco) < CHUNK_SIZE:
                bloco += bytes([128] * (CHUNK_SIZE - len(bloco)))

            # No primeiro bloco já recebemos o 'R' na sincronização acima
            if not primeiro_bloco:
                while ser.read(1) != b'R':
                    pass
            else:
                primeiro_bloco = False

            ser.write(bloco)

    print("Reprodução concluída.")