// Harbor dock: centred, floating, as wide as its icons.
var dock = new Panel;
dock.location = "bottom";
dock.height = 64;
dock.floating = true;
dock.lengthMode = "fit";
dock.alignment = "center";
dock.opacity = "translucent";
dock.hiding = "none";

var grid = dock.addWidget("org.kde.plasma.kickerdash");     // full-screen app grid
grid.currentConfigGroup = ["General"];
grid.writeConfig("icon", "applications-all");

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
// Plasma's own defaults: the user's preferred file manager and browser, a terminal, settings.
// Pin your own apps with right-click > Pin to Task Manager.
tasks.writeConfig("launchers", [
    "preferred://filemanager",
    "preferred://browser",
    "applications:org.kde.konsole.desktop",
    "applications:systemsettings.desktop"
]);

dock.addWidget("org.kde.plasma.marginsseparator");
dock.addWidget("org.kde.plasma.trash");
