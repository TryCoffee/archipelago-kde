// Archipelago top bar: [Arch menu] ............ [stats] [tray] [Fri 4 Dec 18:30]
// No global menu: menus stay in the apps' own windows.
var panel = new Panel;
panel.location = "top";
panel.height = 30;
panel.floating = false;
panel.lengthMode = "fill";
panel.opacity = "translucent";
panel.hiding = "none";

var menu = panel.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
// a name no icon theme has: KDE strips trailing "-parts" when a name is missing, and Papirus has an
// "archipelago" app icon, so "archipelago-arch-symbolic" turned into mountains (2026-12-04)
menu.writeConfig("icon", "archmenulogo-symbolic");   // installed by install.sh

panel.addWidget("org.kde.plasma.panelspacer");

// waybar-style readout as text: CPU, RAM, GPU load + temperature ("GPU 23%  40 °C").
// gpu0 = the first GPU by PCI address (ksystemstats also lists cards handed to a VM, which then read 0):
// apply-mac.sh switches the readout to the first GPU that reports a temperature.
var stats = panel.addWidget("org.kde.plasma.systemmonitor");
stats.currentConfigGroup = ["Appearance"];
stats.writeConfig("chartFace", "org.kde.ksysguard.textonly");
stats.writeConfig("showTitle", false);
stats.currentConfigGroup = ["Sensors"];
stats.writeConfig("highPrioritySensorIds", '["cpu/all/usage","memory/physical/usedPercent","gpu/gpu0/usage","gpu/gpu0/temperature"]');
stats.writeConfig("lowPrioritySensorIds", "[]");
stats.writeConfig("totalSensors", "[]");
// short labels (the defaults are the long localised sensor names) and Arch-blue markers
stats.currentConfigGroup = ["SensorLabels"];
stats.writeConfig("cpu/all/usage", "CPU");
stats.writeConfig("memory/physical/usedPercent", "RAM");
stats.writeConfig("gpu/gpu0/usage", "GPU");
stats.writeConfig("gpu/gpu0/temperature", " ");   // a space: an empty label falls back to the long sensor name
stats.currentConfigGroup = ["SensorColors"];
stats.writeConfig("cpu/all/usage", "23,147,209");
stats.writeConfig("memory/physical/usedPercent", "76,179,236");
stats.writeConfig("gpu/gpu0/usage", "130,205,245");
stats.writeConfig("gpu/gpu0/temperature", "130,205,245,0");   // no marker: reads as part of the GPU item
stats.reloadConfig();

panel.addWidget("org.kde.plasma.systemtray");

var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd d MMM");
clock.writeConfig("dateDisplayFormat", 1);   // date beside the time
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontFamily", "JetBrains Mono");
clock.writeConfig("fontSize", 10);
