# Segurança

- Ações de configuração exigem clique explícito.
- Comandos usam argumentos separados e allowlists; não há shell.
- A aplicação não é executada como root e não chama sudo.
- A configuração da tampa usa um auxiliar dedicado instalado em /usr/libexec e iniciado por pkexec/Polkit.
- O auxiliar aceita somente suspend, hibernate, ignore ou poweroff e grava apenas /etc/systemd/logind.conf.d/90-vibeos-settings.conf e solicita recarga ao systemd-logind; se a recarga falhar, orienta reiniciar.
- Não solicita, exibe ou armazena senhas.
- Volume, dispositivos de áudio, temperatura de cor e iluminação dependem de serviços, drivers e permissões do usuário.
- Perfis ICC são selecionados a partir dos identificadores retornados pelo colord e podem ser recusados se incompatíveis com o monitor.
- O Samsung Device Center lê atributos somente quando eles existem; alterações de firmware e limite de carga passam pelo auxiliar Polkit com allowlist estrita, verificação do valor gravado e sem shell.\n- Block Recording é apresentado com semântica explícita: 1 bloqueia câmera/microfone e 0 permite o uso.\n- O limite de carga aceita somente os valores explicitamente permitidos pelo auxiliar (60, 80, 85 e 100).\n- O controle do teclado só opera em dispositivos *kbd_backlight encontrados em /sys/class/leds.
- Não há promessa de suporte universal: erros de hardware e permissão são apresentados ao usuário.
