# Segurança

- Ações de configuração exigem clique explícito.
- Comandos usam argumentos separados e allowlists; não há shell.
- A aplicação não é executada como root e não chama sudo.
- A configuração da tampa usa um auxiliar dedicado instalado em /usr/libexec e iniciado por pkexec/Polkit.
- O auxiliar aceita somente suspend, hibernate, ignore ou poweroff e grava apenas /etc/systemd/logind.conf.d/90-vibeos-settings.conf e solicita recarga ao systemd-logind; se a recarga falhar, orienta reiniciar.
- O auxiliar envia HUP ao systemd-logind para recarregar a configuração. Se o reload falhar, informa que será necessário reiniciar.
- Não solicita, exibe ou armazena senhas.
- Volume, dispositivos de áudio, temperatura de cor e iluminação dependem de serviços, drivers e permissões do usuário.
- Perfis ICC são selecionados a partir dos identificadores retornados pelo colord e podem ser recusados se incompatíveis com o monitor.
- O controle do teclado só opera em dispositivos *kbd_backlight encontrados em /sys/class/leds.
- Não há promessa de suporte universal: erros de hardware e permissão são apresentados ao usuário.
