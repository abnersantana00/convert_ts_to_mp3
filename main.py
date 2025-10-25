import os
import subprocess
import re
import sys

def obter_duracao(caminho_ts):
    """Obtém a duração total do vídeo em segundos usando ffmpeg."""
    try:
        comando = ["ffmpeg", "-i", caminho_ts]
        resultado = subprocess.run(comando, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        match = re.search(r"Duration:\s(\d+):(\d+):(\d+\.\d+)", resultado.stderr)
        if match:
            horas, minutos, segundos = map(float, match.groups())
            return horas * 3600 + minutos * 60 + segundos
    except Exception:
        pass
    return None

def ts_para_mp3(caminho_ts):
    if not os.path.exists(caminho_ts):
        print("❌ Arquivo não encontrado!")
        return

    caminho_mp3 = os.path.splitext(caminho_ts)[0] + ".mp3"
    duracao_total = obter_duracao(caminho_ts)

    if duracao_total is None:
        print("⚠️ Não foi possível obter a duração do vídeo.")
        return

    print(f"🎬 Convertendo {caminho_ts} → {caminho_mp3}")

    comando = [
        "ffmpeg",
        "-i", caminho_ts,
        "-vn",               # remove vídeo
        "-acodec", "mp3",    # codec mp3
        "-y",                # sobrescrever se já existir
        caminho_mp3
    ]

    processo = subprocess.Popen(
        comando,
        stderr=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        text=True
    )

    padrao_tempo = re.compile(r"time=(\d+):(\d+):(\d+\.\d+)")
    for linha in processo.stderr:
        match = padrao_tempo.search(linha)
        if match:
            h, m, s = map(float, match.groups())
            tempo_atual = h * 3600 + m * 60 + s
            porcentagem = min(100, (tempo_atual / duracao_total) * 100)
            barra = "#" * int(porcentagem // 2)
            sys.stdout.write(f"\r⏳ Progresso: [{barra:<50}] {porcentagem:5.1f}%")
            sys.stdout.flush()

    processo.wait()
    print("\n✅ Conversão concluída!")
    print("📁 Arquivo salvo em:", caminho_mp3)

if __name__ == "__main__":
    caminho = input("Informe o caminho completo do arquivo .ts: ").strip('"')
    ts_para_mp3(caminho)
