from __future__ import annotations

import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gio, GLib

from .system_probe import collect_system_info, get_battery_status, get_tool_status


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
        self.set_default_size(1080, 720)
        self.add_css_class("vibe-window")

        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.set_child(root)

        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        sidebar.set_size_request(250, -1)
        sidebar.add_css_class("sidebar")
        sidebar.set_margin_top(22)
        sidebar.set_margin_start(14)
        sidebar.set_margin_end(14)
        root.append(sidebar)

        brand = Gtk.Label(label="VibeOS")
        brand.add_css_class("brand")
        brand.set_halign(Gtk.Align.START)
        sidebar.append(brand)
        subtitle = Gtk.Label(label="Configurações do sistema")
        subtitle.add_css_class("dim-label")
        subtitle.set_halign(Gtk.Align.START)
        sidebar.append(subtitle)
        sidebar.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

        self.content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        self.content.set_hexpand(True)
        self.content.set_margin_top(30)
        self.content.set_margin_bottom(24)
        self.content.set_margin_start(30)
        self.content.set_margin_end(30)
        root.append(self.content)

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
        footer = Gtk.Label(label="Versão 0.1.0 · Linux")
        footer.add_css_class("dim-label")
        footer.set_halign(Gtk.Align.START)
        sidebar.append(footer)
        self.show_page(None, "overview")

    def clear_content(self):
        child = self.content.get_first_child()
        while child:
            nxt = child.get_next_sibling()
            self.content.remove(child)
            child = nxt

    def heading(self, title: str, description: str):
        title_label = Gtk.Label(label=title)
        title_label.add_css_class("page-title")
        title_label.set_halign(Gtk.Align.START)
        self.content.append(title_label)
        desc = Gtk.Label(label=description)
        desc.add_css_class("dim-label")
        desc.set_halign(Gtk.Align.START)
        desc.set_wrap(True)
        self.content.append(desc)

    def card(self, title: str, value: str):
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

    def show_page(self, _button, page_id: str):
        self.clear_content()
        info = collect_system_info()
        if page_id == "overview":
            self.heading("Visão geral", "Estado do computador e atalhos para os recursos do sistema.")
            self.card("Sistema operacional", str(info["system"]))
            self.card("Processador / arquitetura", str(info["architecture"]))
            self.card("Kernel Linux", str(info["kernel"]))
            self.card("Bateria", get_battery_status())
            self.card("Integrações detectadas",
                      " · ".join(name for name, _, ok in get_tool_status() if ok) or "Nenhuma integração detectada")
        elif page_id == "power":
            self.heading("Energia e bateria", "Informações detectadas. Alterações de energia serão adicionadas com autorização.")
            self.card("Bateria", get_battery_status())
            self.card("Perfis de energia", "Disponível" if info["power_profiles"] else "power-profiles-daemon não detectado")
            self.card("Gerenciamento de sessão", "systemd disponível" if info["systemd"] else "systemd não detectado")
            self.card("Ações", "Suspensão, tampa e hibernação ainda não são alteradas por esta versão.")
        elif page_id == "display":
            self.heading("Tela", "Detecção de recursos de brilho e vídeo.")
            self.card("Controle de brilho", "brightnessctl detectado" if info["brightness"] else "brightnessctl não detectado")
            self.card("Configuração de cor", "Perfis ICC e temperatura de cor serão integrados em uma próxima etapa.")
            self.card("Segurança", "Nenhuma configuração de vídeo foi modificada.")
        elif page_id == "sound":
            self.heading("Som", "Verificação das ferramentas de áudio instaladas.")
            self.card("Servidor de áudio", "Ferramenta de áudio detectada" if info["audio"] else "wpctl/pactl não detectados")
            self.card("Controles", "Volume, saída e microfone serão conectados ao PipeWire na próxima etapa.")
        elif page_id == "network":
            self.heading("Rede e Wi-Fi", "Estado da integração de rede.")
            self.card("NetworkManager", "nmcli detectado" if info["network_manager"] else "NetworkManager não detectado")
            self.card("Segurança", "Senhas e redes salvas não são exibidas.")
        elif page_id == "devices":
            self.heading("Dispositivos", "Detecção de serviços e ferramentas de periféricos.")
            self.card("Bluetooth", "bluetoothctl detectado" if info["bluetooth"] else "Bluetooth não detectado")
            self.card("Teclado iluminado", "Suporte depende do firmware e do driver do equipamento.")
        else:
            self.heading("Diagnóstico", "Verificação somente leitura das integrações disponíveis.")
            for label, command, available in get_tool_status():
                self.card(label, f"Disponível ({command})" if available else f"Não encontrado ({command})")
            self.card("Princípio de segurança", "O MVP não executa comandos privilegiados nem altera configurações do sistema.")


class VibeSettings(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="br.vibeos.Settings",
                         flags=Gio.ApplicationFlags.DEFAULT_FLAGS)

    def do_activate(self):
        window = self.props.active_window
        if not window:
            window = SettingsWindow(self)
        window.present()


def main():
    app = VibeSettings()
    raise SystemExit(app.run(None))
