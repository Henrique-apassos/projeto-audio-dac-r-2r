import numpy as np
from pydub import AudioSegment

ARQUIVO_ENTRADA = 'audio/megalovania-8-bit.mp3'
ARQUIVO_SAIDA = 'audio/megalovania-8-bit.raw'
TAXA_AMOSTRAGEM = 16000  # Deve bater com o Timer1 do Leonardo (8000 Hz -> OCR1A = 1999)

def converter_mp3_para_8bits(entrada: str, saida: str, sample_rate: int):
    print(f"Carregando {entrada}...")
    audio = AudioSegment.from_mp3(entrada)

    # 1. Converte para Mono e faz o downsampling para a taxa do Arduino
    audio = audio.set_channels(1).set_frame_rate(sample_rate)

    # 2. Extrai as amostras brutas para um array NumPy em ponto flutuante
    amostras = np.array(audio.get_array_of_samples(), dtype=np.float32)

    # 3. Normaliza para a faixa [-1.0, +1.0] (aproveita todos os 256 níveis do DAC)
    pico = np.max(np.abs(amostras))
    if pico > 0:
        amostras /= pico

    # 4. Mapeia [-1.0, +1.0] para [0, 255] (Unsigned 8-bit, onde 128 = silêncio / 2,5V)
    niveis_8bits = np.clip(np.round((amostras + 1.0) * 127.5), 0, 255).astype(np.uint8)

    # 5. Salva os bytes puros no arquivo .raw
    niveis_8bits.tofile(saida)

    duracao_seg = len(niveis_8bits) / sample_rate
    print(f"Concluído! Arquivo '{saida}' gerado.")
    print(f"Amostras: {len(niveis_8bits)} | Duração: {duracao_seg:.1f}s | Tamanho: {len(niveis_8bits) / 1024:.1f} KB")

if __name__ == '__main__':
    converter_mp3_para_8bits(ARQUIVO_ENTRADA, ARQUIVO_SAIDA, TAXA_AMOSTRAGEM)