from __future__ import annotations
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gio, Gdk
from .system_probe import collect_system_info, get_battery_status, get_tool_status
from . import controls

PAGES = [
    ("overview", "Visão geral", "go-home-symbolic"),
    ("power", "Energia e bateria", "battery-symbolic"),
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
        for page_id, title, icon in PAGES:
            button = Gtk.Button()
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            row.append(Gtk.Image.new_from_icon_name(icon))
            label = Gtk.Label(label=title)
            label.set_halign(Gtk.Align.START)
            row.append(label)
            button.set_child(row)
            button.add_css_class("flat")
            button.set_halign(Gtk.Align.FILL)
            button.connect("clicked", self.show_page, page_id)
            sidebar.append(button)
        sidebar.append(Gtk.Box(vexpand=True))
        footer = Gtk.Label(label="VibeOS Settings · 0.2.0")
        footer.add_css_class("dim-label")
        footer.set_halign(Gtk.Align.START)
        sidebar.append(footer)
        self.show_page(None, "overview")

    def install_styles(self):
        css = b"""
        .vibe-window { background: #f4f6fa; color: #172033; }
        .sidebar { background: #e9edf5; padding: 14px; border-radius: 18px; }
        .brand { font-size: 28px; font-weight: 800; color: #3157a4; }
        .page-title { font-size: 30px; font-weight: 750; }
        .info-card { background: #ffffff; border: 1px solid #dce2ed; border-radius: 16px; padding: 16px; }
        .card-value { font-size: 15px; font-weight: 600; }
        button { border-radius: 10px; }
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

    def run_action(self, _button, action):
        if action.startswith("profile:"):
            ok, message = controls.set_power_profile(action.split(":", 1)[1])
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
            if info["power_profiles"]:
                self.action_row("Perfil de energia", "Escolha um perfil disponibilizado pelo sistema.",
                    [("Economia", "profile:power-saver"), ("Equilibrado", "profile:balanced"), ("Desempenho", "profile:performance")])
            else:
                self.card("Perfis de energia", "power-profiles-daemon não detectado.")
            self.card("Tampa e suspensão", "A configuração da tampa exige integração logind/Polkit e validação específica; não é alterada nesta versão.")
        elif page_id == "display":
            self.heading("Tela", "Ajuste o brilho pelo controlador reconhecido pelo sistema.")
            self.card("Estado atual", controls.brightness_status())
            if info["brightness"]:
                self.action_row("Brilho", "Altera em passos de 5%. O driver pode exigir permissões locais.",
                    [("Diminuir", "brightness_down"), ("Aumentar", "brightness_up")])
            else:
                self.card("Brilho", "brightnessctl não detectado. Verifique o suporte do driver.")
            self.card("Cor e modo noturno", "Perfis ICC, temperatura e gamma dependem do compositor, driver e monitor.")
        elif page_id == "sound":
            self.heading("Som", "Controles do dispositivo de saída padrão via PipeWire.")
            self.card("Volume atual", controls.audio_status())
            if controls.available("wpctl"):
                self.action_row("Volume", "Ajuste em passos de 5%.",
                    [("Diminuir", "volume_down"), ("Aumentar", "volume_up"), ("Silenciar / ativar", "volume_mute")])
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
            self.card("Teclado iluminado", "O suporte depende do firmware e do driver do equipamento.")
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
