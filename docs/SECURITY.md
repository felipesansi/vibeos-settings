# Segurança

- Alterações somente após clique explícito.
- Comandos fixos em allowlist; não usa shell nem concatena comandos.
- Não executa como root, sudo ou pkexec automaticamente.
- Não solicita, exibe ou armazena senhas.
- Erros de permissão são apresentados ao usuário.
- Integrações privilegiadas com logind/Polkit ficam desativadas até serem implementadas e testadas.
- Os controles disponíveis dependem das ferramentas, serviços, permissões e drivers instalados no computador.
