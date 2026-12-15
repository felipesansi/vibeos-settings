from __future__ import annotations
from pathlib import Path
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gio, Gdk
from .system_probe import collect_system_info, get_battery_status, get_tool_status
from . import controls, advanced, samsung

PAGES = [
    ("overview", "Visão geral", "go-home-symbolic"),
    ("power", "Energia e bateria", "battery-symbolic"),
    ("samsung", "Samsung Device Center", "computer-symbolic"),
    ("display", "Tela", "video-display-symbolic"),
    ("sound", "Som", "audio-volume-high-symbolic"),
    ("network", "Rede e Wi-Fi", "network-wireless-symbolic"),
    ("devices", "Dispositivos", "preferences-system-symbolic"),
    ("diagnostics", "Diagnóstico", "utilities-system-monitor-symbolic"),
]

class SettingsWindow(Gtk.ApplicationWindow):
    def __init__(self, app: Gtk.Application):
        super().__init__(application=app, title="VibeOS Settings")
        self.set_default_size(1120, 760)
        self.add_css_class("vibe-window")
        settings = Gtk.Settings.get_default()
        if settings:
            settings.set_property("gtk-application-prefer-dark-theme", True)
        self.install_styles()
        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.set_child(root)
        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        sidebar.set_size_request(245, -1)
        sidebar.add_css_class("sidebar")
        sidebar.set_margin_top(24)
        sidebar.set_margin_start(14)
        sidebar.set_margin_end(14)
        root.append(sidebar)
        brand = Gtk.Label(label="VibeOS")
        brand.add_css_class("brand")
        brand.set_halign(Gtk.Align.START)
        sidebar.append(brand)
        subtitle = Gtk.Label(label="Central de configurações")
        subtitle.add_css_class("dim-label")
        subtitle.set_halign(Gtk.Align.START)
        sidebar.append(subtitle)
        sidebar.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))
        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroller.set_hexpand(True)
        scroller.set_vexpand(True)
        self.content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.content.set_hexpand(True)
        self.content.set_margin_top(28)
        self.content.set_margin_bottom(24)
        self.content.set_margin_start(28)
        self.content.set_margin_end(28)
        scroller.set_child(self.content)
        root.append(scroller)
        self.nav_buttons = {}
        for page_id, title, icon in PAGES:
            if page_id == "samsung" and not samsung.is_supported_device():
                continue
            button = Gtk.Button()
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            row.append(Gtk.Image.new_from_icon_name(icon))
            label = Gtk.Label(label=title)
            label.set_halign(Gtk.Align.START)
            row.append(label)
            button.set_child(row)
            button.add_css_class("flat")
            button.add_css_class("nav-button")
            button.set_halign(Gtk.Align.FILL)
            button.connect("clicked", self.show_page, page_id)
            self.nav_buttons[page_id] = button
            sidebar.append(button)
        sidebar.append(Gtk.Box(vexpand=True))
        footer = Gtk.Label(label="VibeOS Settings · 0.7.0")
        footer.add_css_class("dim-label")
        footer.set_halign(Gtk.Align.START)
        sidebar.append(footer)
        self.show_page(None, "overview")

    def install_styles(self):
        css = b"""
        * { outline-color: #8b7cff; }
        .vibe-window { background: #101116; color: #f1f0f7; }
        .sidebar { background: #171922; padding: 18px; border: 1px solid #292c38; border-radius: 20px; }
        .brand { font-size: 29px; font-weight: 800; color: #a99cff; letter-spacing: -0.6px; }
        .page-title { font-size: 30px; font-weight: 800; color: #f5f3ff; letter-spacing: -0.5px; }
        .dim-label { color: #a1a3b3; }
        .info-card { background: #191c26; color: #f1f0f7; border: 1px solid #2b2f3d; border-radius: 16px; padding: 18px; }
        .card-value { color: #f1f0f7; font-size: 15px; font-weight: 650; }
        .nav-button { color: #c6c6d2; background: transparent; border: 1px solid transparent; padding: 10px 12px; }
        .nav-button:hover { background: #242735; color: #ffffff; }
        .nav-button:checked, .nav-button.active { background: #302b4c; color: #c4baff; border: 1px solid #49416d; }
        button { border-radius: 10px; padding: 8px 12px; }
        button:not(.flat) { background: #7867d8; color: #ffffff; border: 1px solid #8b7cff; }
        button:not(.flat):hover { background: #8979e8; }
        entry, spinbutton, dropdown, combobox { background: #20232e; color: #f1f0f7; border: 1px solid #383c4b; border-radius: 9px; }
        separator { background: #303341; }
        scrolledwindow, viewport { background: transparent; }
        tooltip { background: #292c39; color: #ffffff; }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        display = Gdk.Display.get_default()
        if display:
            Gtk.StyleContext.add_provider_for_display(
                display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )

    def clear_content(self):
        child = self.content.get_first_child()
        while child:
            nxt = child.get_next_sibling()
            self.content.remove(child)
            child = nxt

    def heading(self, title, description):
        label = Gtk.Label(label=title)
        label.add_css_class("page-title")
        label.set_halign(Gtk.Align.START)
        self.content.append(label)
        desc = Gtk.Label(label=description)
        desc.add_css_class("dim-label")
        desc.set_halign(Gtk.Align.START)
        desc.set_wrap(True)
        self.content.append(desc)

    def card(self, title, value):
        frame = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7)
        frame.add_css_class("info-card")
        label = Gtk.Label(label=title)
        label.add_css_class("dim-label")
        label.set_halign(Gtk.Align.START)
        text = Gtk.Label(label=value)
        text.add_css_class("card-value")
        text.set_halign(Gtk.Align.START)
        text.set_wrap(True)
        frame.append(label)
        frame.append(text)
        self.content.append(frame)

    def action_row(self, title, description, actions):
        frame = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        frame.add_css_class("info-card")
        label = Gtk.Label(label=title)
        label.add_css_class("card-value")
        label.set_halign(Gtk.Align.START)
        frame.append(label)
        detail = Gtk.Label(label=description)
        detail.add_css_class("dim-label")
        detail.set_halign(Gtk.Align.START)
        detail.set_wrap(True)
        frame.append(detail)
        buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        for caption, action in actions:
            button = Gtk.Button(label=caption)
            button.connect("clicked", self.run_action, action)
            buttons.append(button)
        frame.append(buttons)
        self.content.append(frame)

    def power_on_lid_open_control(self, enabled: bool):
        frame = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        frame.add_css_class("info-card")
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        title = Gtk.Label(label="Ligar ao abrir a tampa (mesmo desligado)")
        title.add_css_class("card-value")
        title.set_halign(Gtk.Align.START)
        title.set_hexpand(True)
        switch = Gtk.Switch(active=enabled)
        switch.set_valign(Gtk.Align.CENTER)
        row.append(title)
        row.append(switch)
        frame.append(row)
        detail = Gtk.Label(label="Altera a opção persistente do firmware Samsung. Não controla a suspensão do Linux.")
        detail.add_css_class("dim-label")
        detail.set_halign(Gtk.Align.START)
        detail.set_wrap(True)
        frame.append(detail)
        self._power_lid_switch_handler = switch.connect("notify::active", self.on_power_on_lid_open_changed)
        self._power_lid_switch = switch
        self.content.append(frame)

    def on_power_on_lid_open_changed(self, switch, _pspec):
        enabled = switch.get_active()
        switch.set_sensitive(False)
        ok, message = advanced.set_power_on_lid_open(enabled)
        if ok:
            supported, current, status = advanced.power_on_lid_open_state()
            if not supported or current != enabled:
                ok = False
                message = "O firmware não confirmou a alteração. " + status
        if not ok:
            switch.handler_block(self._power_lid_switch_handler)
            switch.set_active(not enabled)
            switch.handler_unblock(self._power_lid_switch_handler)
        switch.set_sensitive(True)
        dialog = Gtk.MessageDialog(
            transient_for=self, modal=True,
            message_type=Gtk.MessageType.INFO if ok else Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.CLOSE,
            text="Configuração atualizada" if ok else "Não foi possível alterar o firmware",
        )
        dialog.format_secondary_text(message)
        dialog.connect("response", lambda window, _response: window.destroy())
        dialog.present()
    def run_action(self, _button, action):
        if action.startswith("lid:"):
            verb = action.split(":", 1)[1]
            warning = (
                "Esta operação altera o comportamento de energia do computador. "
                "A opção 'Não fazer nada' pode deixar o notebook ligado ao fechar a tampa. "
                "A hibernação depende de swap e suporte do kernel. Alterações da tampa "
                "exigem reinicialização para serem aplicadas. Deseja continuar?"
            )
            confirm = Gtk.MessageDialog(
                transient_for=self,
                modal=True,
                message_type=Gtk.MessageType.WARNING,
                buttons=Gtk.ButtonsType.YES_NO,
                text="Confirmar alteração de energia",
            )
            confirm.format_secondary_text(warning)
            confirm.connect(
                "response",
                lambda window, response: (
                    window.destroy(),
                    self.execute_action(action) if response == Gtk.ResponseType.YES else None,
                ),
            )
            confirm.present()
            return
        self.execute_action(action)

    def execute_action(self, action):
        if action.startswith("samsung:"):
            ok, message = samsung.perform_action(action.split(":", 1)[1])
        elif action.startswith("profile:"):
            ok, message = controls.set_power_profile(action.split(":", 1)[1])
        elif action.startswith("lid:"):
            ok, message = advanced.set_lid_action(action.split(":", 1)[1])
        elif action == "night:reset":
            ok, message = advanced.reset_night_temperature()
        elif action.startswith("night:"):
            ok, message = advanced.set_night_temperature(int(action.split(":", 1)[1]))
        elif action.startswith("audio:"):
            ok, message = advanced.set_audio_default(action.split(":", 1)[1])
        elif action.startswith("icc:"):
            device, profile = action.split(":", 1)[1].split("|", 1)
            ok, message = advanced.apply_color_profile(device, profile)
        elif action.startswith("kbd:"):
            _prefix, device, value = action.split(":", 2)
            ok, message = advanced.set_keyboard_backlight(device, int(value))
        else:
            ok, message = controls.perform(action)
        dialog = Gtk.MessageDialog(
            transient_for=self,
            modal=True,
            message_type=Gtk.MessageType.INFO if ok else Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.CLOSE,
            text="Concluído" if ok else "Não foi possível aplicar",
        )
        dialog.format_secondary_text(message or ("Configuração aplicada." if ok else "Verifique suporte e permissões."))
        dialog.connect("response", lambda window, _response: window.destroy())
        dialog.present()

    def show_page(self, _button, page_id):
        self.clear_content()
        for key, nav_button in self.nav_buttons.items():
            if key == page_id:
                nav_button.add_css_class("active")
            else:
                nav_button.remove_css_class("active")
        info = collect_system_info()
        if page_id == "overview":
            self.heading("Visão geral", "Informações detectadas neste computador.")
            self.card("Sistema operacional", str(info["system"]))
            self.card("Arquitetura", str(info["architecture"]))
            self.card("Kernel Linux", str(info["kernel"]))
            self.card("Bateria", get_battery_status())
            self.card("Áudio", controls.audio_status())
            self.card("Wi-Fi", controls.wifi_status())
        elif page_id == "power":
            self.heading("Energia e bateria", "Consulte a bateria e altere o perfil quando suportado.")
            self.card("Bateria", get_battery_status())
            lid_supported, lid_enabled, lid_status = advanced.power_on_lid_open_state()
            if lid_supported:
                self.power_on_lid_open_control(lid_enabled)
            else:
                self.card("Ligar ao abrir a tampa (mesmo desligado)", lid_status + " O controle só aparece quando o driver Samsung disponibilizar o atributo de firmware.")
            if info["power_profiles"]:
                self.action_row("Perfil de energia", "Escolha um perfil disponibilizado pelo sistema.",
                    [("Economia", "profile:power-saver"), ("Equilibrado", "profile:balanced"), ("Desempenho", "profile:performance")])
            else:
                self.card("Perfis de energia", "power-profiles-daemon não detectado.")
            self.action_row("Ação ao fechar a tampa", "A alteração grava uma configuração específica do VibeOS em systemd-logind e solicita autenticação do administrador via Polkit. Em alguns sistemas, é necessário reiniciar para aplicar.",
                [("Suspender", "lid:suspend"), ("Hibernar", "lid:hibernate"),
                 ("Não fazer nada", "lid:ignore"), ("Desligar", "lid:poweroff"),
                 ("Restaurar padrão", "lid:default")])
            self.action_row("Ações imediatas", "Solicita autenticação via Polkit antes de enviar a ação ao systemd.",
                [("Suspender agora", "lid:suspend-now"), ("Hibernar agora", "lid:hibernate-now")])
            self.card("Observação", "A hibernação só funciona se estiver configurada no sistema. Docking stations e políticas corporativas podem sobrescrever a ação.")
        elif page_id == "samsung":
            self.heading("Samsung Device Center", "Controles de firmware e hardware disponibilizados pelo driver nativo Samsung Galaxy Book.")
            model = samsung.read(Path("/sys/class/dmi/id/product_name")) or "Samsung"
            self.card("Equipamento detectado", model)
            battery = samsung.battery_info()
            if battery.get("present"):
                health = battery.get("health_percent")
                health_text = f"{health:.1f}%" if health is not None else "Não calculada"
                self.card("Saúde estimada da bateria", f"{health_text} · {battery.get('cycles') or 'Ciclos desconhecidos'} ciclos")
                self.card("Bateria", f"{battery.get('capacity')}% · {battery.get('status') or 'Estado desconhecido'} · Capacidade máxima {battery.get('charge_full')} / projeto {battery.get('charge_full_design')} µAh")
                if battery.get("charge_limit_supported"):
                    self.card("Limite atual de carga", f"{battery.get('charge_limit')}%")
                    self.action_row("Limite de carregamento", "Escolha um limite. A alteração requer autenticação administrativa.", [("60%", "samsung:charge:60"), ("80%", "samsung:charge:80"), ("85%", "samsung:charge:85"), ("100%", "samsung:charge:100")])
                else:
                    self.card("Limite de carregamento", "O kernel não disponibilizou charge_control_end_threshold.")
            else:
                self.card("Bateria", "Nenhuma bateria compatível detectada.")
            lid = samsung.firmware_attribute(samsung.LID_ATTRIBUTE)
            if lid["supported"]:
                current = "Ativado" if lid["value"] == "1" else "Desativado"
                self.action_row("Ligar ao abrir a tampa", f"Estado lido do firmware: {current}. Opção persistente mesmo com o notebook desligado.", [("Ativar", "samsung:lid:on"), ("Desativar", "samsung:lid:off")])
            else:
                self.card("Ligar ao abrir a tampa", "Atributo power_on_lid_open não exposto.")
            recording = samsung.firmware_attribute(samsung.RECORDING_ATTRIBUTE)
            if recording["supported"]:
                blocked = recording["value"] == "1"
                state = "ATIVADO" if blocked else "DESATIVADO"
                self.action_row("Privacidade de câmera e microfone", f"Bloqueio de gravação: {state}. Ativar bloqueia câmera e microfone pelo firmware Samsung.", [("Bloquear", "samsung:recording:on"), ("Permitir", "samsung:recording:off")])
            else:
                self.card("Privacidade de câmera e microfone", "O firmware não expôs block_recording.")
            active_profile, profiles = samsung.power_profile_info()
            if profiles:
                self.action_row("Perfil de energia", f"Perfil atual: {active_profile or 'desconhecido'}", [("Economia", "samsung:profile:power-saver"), ("Equilibrado", "samsung:profile:balanced"), ("Desempenho", "samsung:profile:performance")])
            else:
                self.card("Perfis de energia", "power-profiles-daemon não informou perfis disponíveis.")
            backlights = samsung.keyboard_backlights()
            self.card("Iluminação do teclado", "; ".join(f"{d}: {v}/{m}" for d, v, m in backlights) if backlights else "Nenhum LED kbd_backlight foi exposto pelo kernel.")
            usb = samsung.firmware_attribute("usb_charging")
            self.card("USB Charging", f"Estado: {usb.get('value')}" if usb["supported"] else "Não disponibilizado pelo firmware deste X30.")
            for label, value in samsung.diagnostics():
                self.card(label, value)
            self.card("Segurança", "As alterações exigem clique explícito e autenticação Polkit. Abrir esta página não modifica configurações.")
        elif page_id == "display":
            self.heading("Tela", "Ajuste o brilho pelo controlador reconhecido pelo sistema.")
            self.card("Estado atual", controls.brightness_status())
            if info["brightness"]:
                self.action_row("Brilho", "Altera em passos de 5%. O driver pode exigir permissões locais.",
                    [("Diminuir", "brightness_down"), ("Aumentar", "brightness_up")])
            else:
                self.card("Brilho", "brightnessctl não detectado. Verifique o suporte do driver.")
            self.card("Perfis ICC", advanced.color_profile_status())
            icc_options = advanced.color_profile_options()
            for device, profile, label in icc_options[:8]:
                self.action_row("Perfil de cor", f"Aplicar {label} ao monitor {device[:32]}",
                    [("Aplicar perfil", f"icc:{device}|{profile}")])
            if advanced.night_light_supported():
                self.action_row("Temperatura de cor / modo noturno", "Gammastep aplica uma temperatura temporária. A disponibilidade depende da sessão gráfica e do compositor.",
                    [("Quente 3500 K", "night:3500"), ("Leitura 4000 K", "night:4000"),
                     ("Neutro 4500 K", "night:4500"), ("Desativar / padrão", "night:reset")])
            else:
                self.card("Modo noturno", "Gammastep não detectado. Instale gammastep; sessões Wayland/X11 podem ter compatibilidades diferentes.")
        elif page_id == "sound":
            self.heading("Som", "Controles do dispositivo de saída padrão via PipeWire.")
            self.card("Volume atual", controls.audio_status())
            if controls.available("wpctl"):
                self.action_row("Volume", "Ajuste em passos de 5%.",
                    [("Diminuir", "volume_down"), ("Aumentar", "volume_up"), ("Silenciar / ativar", "volume_mute")])
                devices = advanced.audio_devices()
                for title, key in [("Saídas de áudio", "sinks"), ("Entradas / microfones", "sources")]:
                    entries = devices[key]
                    if entries:
                        actions = [(("Padrão: " if is_default else "Usar: ") + name[:28], f"audio:{device_id}")
                                   for device_id, name, is_default in entries[:8]]
                        self.action_row(title, "Clique para definir o dispositivo padrão do sistema.", actions)
                    else:
                        self.card(title, "Nenhum dispositivo listado pelo PipeWire.")
            else:
                self.card("Áudio", "wpctl não detectado. Instale PipeWire e WirePlumber.")
        elif page_id == "network":
            self.heading("Rede e Wi-Fi", "Controle o rádio Wi-Fi via NetworkManager.")
            self.card("Estado do Wi-Fi", controls.wifi_status())
            if info["network_manager"]:
                self.action_row("Rádio Wi-Fi", "Ativar/desativar o rádio Wi-Fi; não altera conexões cabeadas.",
                    [("Ativar Wi-Fi", "wifi_on"), ("Desativar Wi-Fi", "wifi_off")])
            else:
                self.card("NetworkManager", "nmcli não encontrado.")
            self.card("Privacidade", "Senhas e redes salvas não são exibidas.")
        elif page_id == "devices":
            self.heading("Dispositivos", "Estado do Bluetooth e periféricos.")
            self.card("Bluetooth", controls.bluetooth_status())
            if info["bluetooth"]:
                self.action_row("Rádio Bluetooth", "Controla o adaptador padrão.",
                    [("Ligar", "bluetooth_on"), ("Desligar", "bluetooth_off")])
            backlights = advanced.keyboard_backlights()
            if backlights:
                for device, current, maximum in backlights:
                    mid = max(0, maximum // 2)
                    self.card("Iluminação do teclado", f"{device}: nível atual {current}/{maximum}")
                    self.action_row("Nível de iluminação", "A escrita pode ser bloqueada pelas permissões do kernel/udev; o app não eleva privilégios automaticamente.",
                        [("Desligar", f"kbd:{device}:0"), ("Médio", f"kbd:{device}:{mid}"),
                         ("Máximo", f"kbd:{device}:{maximum}")])
            else:
                self.card("Teclado iluminado", "Nenhum dispositivo *kbd_backlight foi exposto em /sys/class/leds. O notebook pode não oferecer controle por software.")
        else:
            self.heading("Diagnóstico", "Verificações locais de ferramentas e serviços.")
            for label, command, exists in get_tool_status():
                self.card(label, f"Disponível ({command})" if exists else f"Não encontrado ({command})")
            self.card("Segurança", "Ações somente após clique explícito, com argumentos permitidos e sem elevação automática.")

class VibeSettings(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="br.vibeos.Settings", flags=Gio.ApplicationFlags.DEFAULT_FLAGS)
    def do_activate(self):
        window = self.props.active_window
        if not window:
            window = SettingsWindow(self)
        window.present()

def main():
    app = VibeSettings()
    raise SystemExit(app.run(None))
