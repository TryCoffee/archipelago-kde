// Harbor top bar: [KDE logo menu] [global menu .............] [tray] [Fri 4 Dec 18:30]
var panel = new Panel;
panel.location = "top";
panel.height = 30;
panel.floating = false;
panel.lengthMode = "fill";
panel.opacity = "translucent";
panel.hiding = "none";

var menu = panel.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
// The KDE logo under our own name: MacTahoe maps every start-here name to the Apple
// logo, and Plasma resolves even a file path by its icon name (seen 2026-12-04).
// install.sh puts assets/harbormenulogo-symbolic.svg into ~/.local/share/icons/hicolor.
menu.writeConfig("icon", "harbormenulogo-symbolic");

panel.addWidget("org.kde.plasma.appmenu");
panel.addWidget("org.kde.plasma.panelspacer");
panel.addWidget("org.kde.plasma.systemtray");

var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd d MMM");
clock.writeConfig("dateDisplayFormat", 1);   // date beside the time
