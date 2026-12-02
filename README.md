# VibeOS Settings

Central de configurações GTK 4 para Linux Mint e distribuições Linux compatíveis.

## Recursos da versão 0.2

- Visão geral do sistema, kernel, arquitetura e bateria.
- Diagnóstico das ferramentas e serviços locais.
- Brilho em passos de 5% via brightnessctl.
- Volume e mute em passos de 5% via PipeWire/wireplumber (wpctl).
- Rádio Wi-Fi via NetworkManager (nmcli).
- Bluetooth via BlueZ (bluetoothctl).
- Perfis de energia via power-profiles-daemon (powerprofilesctl).
- Comandos fixos, sem shell, disparados somente por clique explícito.

Os controles aparecem apenas quando a ferramenta correspondente é detectada. O resultado depende também de permissões, serviço ativo, driver e hardware. O app não usa sudo nem altera arquivos privilegiados.

## Instalar dependências no Linux Mint

```bash
sudo apt update
sudo apt install -y python3 python3-gi gir1.2-gtk-4.0 network-manager bluez brightnessctl pipewire-bin wireplumber power-profiles-daemon
```

Alguns pacotes podem não estar disponíveis ou não ser necessários em todas as versões do Mint. Instale apenas os que correspondem aos recursos desejados.

## Executar a partir do código

```bash
git clone https://github.com/felipesansi/vibeos-settings.git
cd vibeos-settings
python3 -m vibesettings
```

Se o Python padrão não encontrar PyGObject, execute com o Python do sistema (normalmente /usr/bin/python3), pois o pacote GTK é fornecido pela distribuição.

## Gerar pacote DEB

```bash
bash packaging/build-deb.sh
```

O script cria um pacote local em dist/. Ele não instala o pacote automaticamente.

## Limitações conhecidas

- Tampa do notebook, suspensão e hibernação ainda não são configuráveis.
- Seleção avançada de dispositivos de áudio e microfone ainda não está implementada.
- Perfis ICC, gamma e modo noturno dependem do compositor e do driver e ainda não são alterados.
- Teclado iluminado e sensores dependem do hardware e ainda não têm controles.
- O pacote DEB e a interface precisam ser validados no equipamento-alvo antes de uso diário.

Consulte [ROADMAP](docs/ROADMAP.md) e [SECURITY](docs/SECURITY.md).
