# VibeOS Settings

Central de configurações nativa para Linux, com interface inspirada na organização de painéis de configurações de dispositivos modernos.

## Objetivos

- Interface GTK 4 com navegação lateral e páginas de configuração.
- Diagnóstico real do hardware e dos serviços disponíveis.
- Integração gradual com NetworkManager, PipeWire, UPower, systemd-logind e ferramentas de brilho.
- Não exibir controles fictícios: recursos indisponíveis no equipamento serão identificados como não suportados.
- Operações administrativas somente com autorização explícita do usuário via Polkit.

## Requisitos

- Linux Mint ou distribuição Linux compatível.
- Python 3.10 ou superior.
- GTK 4 e PyGObject.

## Desenvolvimento

A primeira versão será um MVP de interface e diagnóstico. Recursos que alteram configurações do sistema serão implementados por etapas, com verificações de suporte e permissões.

## Estado

Em desenvolvimento inicial.
