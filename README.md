# VibeOS Settings

Central de configurações nativa para Linux, com interface GTK 4 e navegação lateral.

## Funcionalidades do MVP

- Visão geral do sistema operacional, kernel e arquitetura.
- Leitura básica do estado da bateria.
- Diagnóstico das integrações NetworkManager, PipeWire/PulseAudio, Bluetooth, brilho e perfis de energia.
- Páginas iniciais para energia, tela, som, rede e dispositivos.
- Verificações somente leitura: esta versão não altera configurações do sistema nem executa comandos privilegiados.

## Requisitos

- Linux Mint ou distribuição Linux compatível.
- Python 3.10 ou superior.
- GTK 4 e PyGObject.

No Linux Mint/Ubuntu, instale as dependências:

```bash
sudo apt update
sudo apt install -y python3 python3-gi gir1.2-gtk-4.0
```

## Executar

Clone o repositório e execute:

```bash
git clone https://github.com/felipesansi/vibeos-settings.git
cd vibeos-settings
python3 -m vibesettings
```

Ou use o script:

```bash
bash scripts/run.sh
```

## Segurança

- Não solicita nem armazena senhas.
- Não altera configurações do computador nesta versão.
- Operações administrativas futuras deverão solicitar autorização explícita via Polkit.
- Recursos não detectados são apresentados como indisponíveis, sem simular suporte.

## Roadmap

Consulte [docs/ROADMAP.md](docs/ROADMAP.md).

**Estado:** MVP inicial publicado; ainda precisa ser executado e validado no Linux Mint.
