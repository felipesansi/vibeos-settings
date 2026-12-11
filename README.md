# VibeOS Settings

Central de configurações GTK 4 para Linux Mint e distribuições compatíveis.

## Recursos da versão 0.6.0

- Interface GTK 4 com tema escuro, contraste aprimorado, cartões e navegação com seção ativa.
- Ícone próprio no menu de aplicativos do Linux Mint.
- Controle Samsung Power On Lid Open validado no hardware compatível; requer o driver `samsung-galaxybook` e autorização Polkit.
- Controle de limite de carga da bateria em 85% ou 100%, quando o kernel expõe `charge_control_end_threshold`; alteração protegida por Polkit.

- Visão geral do sistema, kernel, arquitetura e bateria.
- Brilho de tela via brightnessctl.
- Volume, mute e seleção de saída/entrada padrão via PipeWire/WirePlumber.
- Wi-Fi via NetworkManager.
- Bluetooth via BlueZ.
- Perfis de energia via power-profiles-daemon.
- Ação ao fechar a tampa e comandos de suspender/hibernar agora via systemd-logind, com autenticação Polkit.
- Controle de ligar ao abrir a tampa mesmo com o notebook desligado, quando o driver Samsung expõe o atributo `power_on_lid_open`; a alteração é aplicada diretamente ao firmware com autenticação Polkit.
- Descoberta e aplicação de perfis ICC via colord.
- Temperatura de cor manual e restauração via gammastep.
- Detecção e ajuste do teclado iluminado quando o kernel expõe um dispositivo kbd_backlight.

Os controles são apresentados conforme as ferramentas e dispositivos detectados. O resultado também depende do serviço ativo, da sessão gráfica, dos drivers e das permissões locais.

## Dependências

No Linux Mint/Ubuntu, instale o conjunto básico:

```bash
sudo apt update
sudo apt install -y python3 python3-gi gir1.2-gtk-4.0 policykit-1
```

Para habilitar os recursos opcionais:

```bash
sudo apt install -y network-manager bluez brightnessctl pipewire-bin wireplumber power-profiles-daemon gammastep colord
```

Alguns nomes de pacotes podem variar conforme a versão da distribuição. Não é obrigatório instalar tudo.

## Executar em desenvolvimento

```bash
git clone https://github.com/felipesansi/vibeos-settings.git
cd vibeos-settings
python3 -m vibesettings
```

Use o Python do sistema quando o PyGObject tiver sido instalado pelos pacotes da distribuição.

## Instalar no Linux Mint

Na pasta do repositório, execute:

```bash
bash packaging/install.sh
```

O script gera o pacote DEB e instala o VibeOS Settings no sistema. Depois, abra o menu do Linux Mint e pesquise por **VibeOS Settings**. O aplicativo terá um atalho próprio e abrirá sem terminal.

## Gerar somente o pacote DEB

```bash
bash packaging/build-deb.sh
```

O pacote será criado em `dist/vibeos-settings_0.6.0_all.deb`. Para instalar manualmente:

```bash
sudo apt install ./dist/vibeos-settings_0.6.0_all.deb
```

A ação da tampa usa o auxiliar instalado pelo pacote e solicita autenticação do administrador via Polkit. Não execute o aplicativo inteiro como root.

## Limitações importantes

- O limite de carga em 85%/100% depende de o driver do equipamento expor `charge_control_end_threshold` em `/sys/class/power_supply/BAT*/`; o aplicativo não simula suporte quando o atributo não existe.
- O controle de ligar ao abrir a tampa depende do suporte do firmware e do driver `samsung-galaxybook`; se o kernel não expuser `power_on_lid_open`, o aplicativo informa que o controle não está disponível em vez de simular uma alteração.
- A ação ao fechar a tampa grava um override do systemd-logind com autenticação Polkit e confirmação na interface. É necessário reiniciar o computador para aplicar. Hibernação só funciona se estiver configurada no sistema; políticas do fabricante/dock podem prevalecer.
- O modo noturno é manual nesta versão; agendamento automático ainda não está implementado. Gammastep depende do compositor e da sessão X11/Wayland.
- Perfis ICC dependem de colord, monitores reconhecidos e perfis já associados ao respectivo monitor; o app não importa perfis ICC externos.
- A iluminação do teclado só aparece se o kernel expuser um LED `*kbd_backlight`; permissões udev podem impedir a alteração sem configuração administrativa.
- Seleção de dispositivos de áudio depende da saída do `wpctl` e da versão do WirePlumber.
- O projeto ainda precisa de validação física no Linux Mint e no hardware de destino antes de ser considerado estável.

Consulte [ROADMAP](docs/ROADMAP.md) e [SECURITY](docs/SECURITY.md).
