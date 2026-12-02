# Roadmap

## 0.1 — Base
- [x] Interface GTK 4, navegação, visão geral e diagnóstico.
- [x] Leitura básica da bateria.

## 0.2 — Controles locais
- [x] Brilho via brightnessctl quando disponível.
- [x] Volume e mute via wpctl.
- [x] Rádio Wi-Fi via NetworkManager.
- [x] Bluetooth via bluetoothctl.
- [x] Perfis de energia via powerprofilesctl.
- [x] Ações somente após clique, comandos em allowlist e sem shell.

## 0.3 — Integrações avançadas
- [ ] D-Bus assíncrono para NetworkManager, BlueZ, UPower e power-profiles-daemon.
- [ ] Seleção de dispositivos de áudio e microfone via PipeWire.
- [ ] Tampa/suspensão via logind + Polkit.
- [ ] Brilho por dispositivo e atalhos.
- [ ] Perfis ICC, temperatura de cor e modo noturno conforme compositor.
- [ ] Diagnóstico térmico e sensores.

## 1.0 — Distribuição
- [ ] Testes em Linux Mint Cinnamon e outras sessões.
- [ ] Testes automatizados e CI.
- [ ] Pacote DEB, ícone, menu e atualização.
