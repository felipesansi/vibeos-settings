# Roadmap

## 0.1 — Base
- [x] Interface GTK 4, navegação, visão geral e diagnóstico.
- [x] Leitura básica da bateria.

## 0.2 — Controles locais
- [x] Brilho via brightnessctl.
- [x] Volume e mute via wpctl.
- [x] Rádio Wi-Fi via NetworkManager.
- [x] Bluetooth via bluetoothctl.
- [x] Perfis de energia via power-profiles-daemon.
- [x] Ações por clique explícito, allowlist e sem shell.

## 0.3 — Integrações avançadas
- [x] Ação ao fechar tampa via auxiliar root estrito e autenticação Polkit.
- [x] Seleção de saída e entrada padrão via PipeWire/WirePlumber (wpctl).
- [x] Descoberta e aplicação de perfis ICC via colord.
- [x] Temperatura de cor manual e restauração via gammastep.
- [x] Detecção e controle de LEDs de teclado expostos em sysfs via brightnessctl.
- [ ] Agendamento automático do modo noturno, dependente da sessão gráfica/localização.
- [ ] Suspensão/hibernação sob teste em hardware real.
- [ ] Integração D-Bus assíncrona para NetworkManager, BlueZ e UPower.

## 1.0 — Distribuição e validação
- [x] Script de geração do pacote DEB.
- [x] CI para sintaxe, testes e geração de artefato DEB.
- [x] Identificação de Linux Mint e Zorin OS via `/etc/os-release`.
- [x] Testes unitários para Mint, Zorin e distribuições desconhecidas.
- [ ] Testes em Linux Mint Cinnamon no equipamento-alvo.
- [ ] Testes em Zorin OS no equipamento-alvo.
- [ ] Testes em Wayland e X11.
- [ ] Validação de permissões udev/Polkit para cada hardware.
