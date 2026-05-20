import json
import os
import csv
import argparse
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich import box
from rich.text import Text
console = Console()
DATA_FILE = "inventory.json"
LOG_FILE = "activity_log.csv"
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"components": {}, "boms": {}}
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)
def log_activity(action, detail):
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), action, detail])
def add_component(data):
    console.print(Panel("[bold cyan]Add New Component[/bold cyan]", box=box.ROUNDED))
    part_id   = Prompt.ask("Part ID (e.g. R-001)").upper().strip()
    if part_id in data["components"]:
        console.print(f"[yellow]⚠  Part ID '{part_id}' already exists. Use 'update' to modify.[/yellow]")
        return
    name      = Prompt.ask("Component Name").strip()
    category  = Prompt.ask("Category (e.g. Resistor, Capacitor, IC)").strip()
    qty       = int(Prompt.ask("Quantity in Stock", default="0"))
    unit      = Prompt.ask("Unit (pcs/m/kg)", default="pcs").strip()
    min_stock = int(Prompt.ask("Minimum Stock Level (for low-stock alert)", default="10"))
    unit_cost = float(Prompt.ask("Unit Cost (₹)", default="0.0"))
    supplier  = Prompt.ask("Supplier Name", default="—").strip()
    location  = Prompt.ask("Storage Location (e.g. Bin-A3)", default="—").strip()
    notes     = Prompt.ask("Notes (optional)", default="").strip()
    data["components"][part_id] = {
        "name":      name,
        "category":  category,
        "qty":       qty,
        "unit":      unit,
        "min_stock": min_stock,
        "unit_cost": unit_cost,
        "supplier":  supplier,
        "location":  location,
        "notes":     notes,
        "added_on":  datetime.now().strftime("%Y-%m-%d"),
    }
    save_data(data)
    log_activity("ADD", f"{part_id} - {name} (qty:{qty})")
    console.print(f"\n[green]✓ Component '{part_id} - {name}' added successfully![/green]")
def list_components(data, category_filter=None, low_stock_only=False):
    components = data["components"]
    if not components:
        console.print("[yellow]No components in inventory yet.[/yellow]")
        return
    table = Table(
        title="📦 Inventory",
        box=box.ROUNDED,
        show_lines=True,
        header_style="bold magenta"
    )
    table.add_column("Part ID",   style="bold cyan", no_wrap=True)
    table.add_column("Name",      style="white")
    table.add_column("Category",  style="dim")
    table.add_column("Qty",       justify="right")
    table.add_column("Min Stock", justify="right")
    table.add_column("Unit Cost", justify="right", style="green")
    table.add_column("Supplier",  style="dim")
    table.add_column("Location",  style="dim")
    table.add_column("Status",    justify="center")
    shown = 0
    for pid, c in components.items():
        if category_filter and c["category"].lower() != category_filter.lower():
            continue
        if low_stock_only and c["qty"] >= c["min_stock"]:
            continue
        qty_text = str(c["qty"])
        if c["qty"] < c["min_stock"]:
            status = "[red]⚠ LOW[/red]"
            qty_text = f"[red]{c['qty']}[/red]"
        elif c["qty"] == 0:
            status = "[red]✗ OUT[/red]"
        else:
            status = "[green]✓ OK[/green]"
        table.add_row(
            pid,
            c["name"],
            c["category"],
            qty_text + f" {c['unit']}",
            str(c["min_stock"]),
            f"₹{c['unit_cost']:.2f}",
            c["supplier"],
            c["location"],
            status,
        )
        shown += 1
    if shown == 0:
        console.print("[yellow]No components match the filter.[/yellow]")
    else:
        console.print(table)
        console.print(f"[dim]Showing {shown} component(s)[/dim]")
def update_stock(data):
    console.print(Panel("[bold cyan]Update Stock Quantity[/bold cyan]", box=box.ROUNDED))
    list_components(data)

    part_id = Prompt.ask("\nEnter Part ID to update").upper().strip()
    if part_id not in data["components"]:
        console.print(f"[red]✗ Part ID '{part_id}' not found.[/red]")
        return
    c = data["components"][part_id]
    console.print(f"[cyan]Current stock: {c['qty']} {c['unit']}[/cyan]")
    action = Prompt.ask("Action", choices=["add", "remove", "set"], default="add")
    amount = int(Prompt.ask("Amount"))
    old_qty = c["qty"]
    if action == "add":
        c["qty"] += amount
    elif action == "remove":
        if amount > c["qty"]:
            console.print("[red]✗ Cannot remove more than current stock.[/red]")
            return
        c["qty"] -= amount
    elif action == "set":
        c["qty"] = amount
    save_data(data)
    log_activity("STOCK_UPDATE", f"{part_id}: {old_qty} → {c['qty']} ({action} {amount})")
    console.print(f"[green]✓ Stock updated: {old_qty} → {c['qty']} {c['unit']}[/green]")

    if c["qty"] < c["min_stock"]:
        console.print(f"[yellow]⚠ Warning: '{part_id}' is below minimum stock level ({c['min_stock']})![/yellow]")
def delete_component(data):
    part_id = Prompt.ask("Part ID to delete").upper().strip()
    if part_id not in data["components"]:
        console.print(f"[red]✗ Part ID '{part_id}' not found.[/red]")
        return
    name = data["components"][part_id]["name"]
    if Confirm.ask(f"Delete '{part_id} - {name}'?"):
        del data["components"][part_id]
        save_data(data)
        log_activity("DELETE", f"{part_id} - {name}")
        console.print(f"[green]✓ '{part_id}' deleted.[/green]")
def search_components(data):
    query = Prompt.ask("Search (name / part ID / category)").strip().lower()
    components = data["components"]
    table = Table(title=f"🔍 Search: '{query}'", box=box.ROUNDED, header_style="bold magenta")
    table.add_column("Part ID",  style="bold cyan")
    table.add_column("Name",     style="white")
    table.add_column("Category", style="dim")
    table.add_column("Qty",      justify="right")
    table.add_column("Status",   justify="center")
    found = 0
    for pid, c in components.items():
        if query in pid.lower() or query in c["name"].lower() or query in c["category"].lower():
            status = "[red]⚠ LOW[/red]" if c["qty"] < c["min_stock"] else "[green]✓ OK[/green]"
            table.add_row(pid, c["name"], c["category"], f"{c['qty']} {c['unit']}", status)
            found += 1
    if found == 0:
        console.print("[yellow]No components found.[/yellow]")
    else:
        console.print(table)
def create_bom(data):
    console.print(Panel("[bold cyan]Create New BOM[/bold cyan]", box=box.ROUNDED))
    bom_id  = Prompt.ask("BOM ID (e.g. BOM-001)").upper().strip()
    if bom_id in data["boms"]:
        console.print(f"[yellow]BOM '{bom_id}' already exists.[/yellow]")
        return
    product = Prompt.ask("Product / Assembly Name").strip()
    version = Prompt.ask("Version", default="v1.0").strip()
    items = []
    console.print("\n[dim]Add components to this BOM. Type 'done' when finished.[/dim]")
    list_components(data)
    while True:
        pid = Prompt.ask("\nPart ID (or 'done')").upper().strip()
        if pid == "DONE":
            break
        if pid not in data["components"]:
            console.print(f"[red]✗ '{pid}' not found in inventory.[/red]")
            continue
        qty_needed = int(Prompt.ask(f"Quantity of {pid} needed per unit", default="1"))
        items.append({"part_id": pid, "qty_needed": qty_needed})
        console.print(f"[green]+ Added {pid} x{qty_needed}[/green]")
    if not items:
        console.print("[yellow]No items added. BOM not saved.[/yellow]")
        return
    data["boms"][bom_id] = {
        "product":    product,
        "version":    version,
        "items":      items,
        "created_on": datetime.now().strftime("%Y-%m-%d"),
    }
    save_data(data)
    log_activity("BOM_CREATE", f"{bom_id} - {product} ({len(items)} items)")
    console.print(f"\n[green]✓ BOM '{bom_id}' created with {len(items)} component(s).[/green]")
def list_boms(data):
    if not data["boms"]:
        console.print("[yellow]No BOMs created yet.[/yellow]")
        return
    table = Table(title="📋 Bills of Materials", box=box.ROUNDED, header_style="bold magenta")
    table.add_column("BOM ID",   style="bold cyan")
    table.add_column("Product",  style="white")
    table.add_column("Version",  style="dim")
    table.add_column("Parts",    justify="right")
    table.add_column("Created",  style="dim")
    for bid, b in data["boms"].items():
        table.add_row(bid, b["product"], b["version"], str(len(b["items"])), b["created_on"])
    console.print(table)
def verify_bom(data):
    console.print(Panel("[bold cyan]Verify BOM Against Inventory[/bold cyan]", box=box.ROUNDED))
    list_boms(data)
    bom_id = Prompt.ask("\nBOM ID to verify").upper().strip()
    if bom_id not in data["boms"]:
        console.print(f"[red]✗ BOM '{bom_id}' not found.[/red]")
        return
    bom   = data["boms"][bom_id]
    units = int(Prompt.ask(f"How many units of '{bom['product']}' to build?", default="1"))
    console.print(f"\n[bold]Verifying BOM: {bom_id} - {bom['product']} ({bom['version']}) × {units} unit(s)[/bold]\n")
    table = Table(box=box.ROUNDED, header_style="bold magenta", show_lines=True)
    table.add_column("Part ID",   style="bold cyan")
    table.add_column("Name",      style="white")
    table.add_column("Needed",    justify="right")
    table.add_column("In Stock",  justify="right")
    table.add_column("Shortfall", justify="right")
    table.add_column("Status",    justify="center")
    total_cost  = 0.0
    all_ok      = True
    for item in bom["items"]:
        pid      = item["part_id"]
        needed   = item["qty_needed"] * units
        if pid not in data["components"]:
            table.add_row(pid, "[dim]Not found[/dim]", str(needed), "—", "—", "[red]✗ MISSING[/red]")
            all_ok = False
            continue
        c = data["components"][pid]
        in_stock = c["qty"]
        shortfall = max(0, needed - in_stock)
        cost      = needed * c["unit_cost"]
        total_cost += cost
        if shortfall == 0:
            status = "[green]✓ OK[/green]"
            short_text = "—"
        else:
            status = "[red]✗ SHORT[/red]"
            short_text = f"[red]-{shortfall}[/red]"
            all_ok = False
        table.add_row(pid, c["name"], f"{needed} {c['unit']}", f"{in_stock} {c['unit']}", short_text, status)
    console.print(table)
    console.print(f"\n[bold]Estimated Total Cost:[/bold] [green]₹{total_cost:.2f}[/green]")
    if all_ok:
        console.print(f"\n[bold green]✅ All components available — ready to build {units} unit(s)![/bold green]")
    else:
        console.print(f"\n[bold red]❌ Shortfalls detected — cannot build {units} unit(s) without restocking.[/bold red]")
    log_activity("BOM_VERIFY", f"{bom_id} x{units} - {'OK' if all_ok else 'SHORTFALL'}")
def dashboard(data):
    components = data["components"]
    boms       = data["boms"]
    total_parts  = len(components)
    total_boms   = len(boms)
    low_stock    = [pid for pid, c in components.items() if 0 < c["qty"] < c["min_stock"]]
    out_of_stock = [pid for pid, c in components.items() if c["qty"] == 0]
    total_value  = sum(c["qty"] * c["unit_cost"] for c in components.values())
    categories   = list(set(c["category"] for c in components.values()))
    console.print(Panel(
        Text("Inventory & BOM Tracker", justify="center", style="bold white"),
        style="bold blue",
        box=box.DOUBLE_EDGE
    ))
    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    table.add_column("Metric", style="dim")
    table.add_column("Value",  style="bold")
    table.add_row("Total Components",    f"[cyan]{total_parts}[/cyan]")
    table.add_row("Total BOMs",          f"[cyan]{total_boms}[/cyan]")
    table.add_row("Categories",          f"[cyan]{len(categories)}[/cyan]")
    table.add_row("Inventory Value",     f"[green]₹{total_value:,.2f}[/green]")
    table.add_row("Low Stock Items",     f"[yellow]{len(low_stock)}[/yellow]")
    table.add_row("Out of Stock Items",  f"[red]{len(out_of_stock)}[/red]")
    console.print(table)
    if low_stock:
        console.print("\n[yellow]⚠  Low Stock:[/yellow] " + ", ".join(low_stock))
    if out_of_stock:
        console.print("[red]✗  Out of Stock:[/red] " + ", ".join(out_of_stock))
def export_inventory(data):
    filename = f"inventory_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Part ID", "Name", "Category", "Qty", "Unit", "Min Stock",
                         "Unit Cost (₹)", "Supplier", "Location", "Notes", "Added On"])
        for pid, c in data["components"].items():
            writer.writerow([pid, c["name"], c["category"], c["qty"], c["unit"],
                             c["min_stock"], c["unit_cost"], c["supplier"], c["location"],
                             c["notes"], c["added_on"]])
    console.print(f"[green]✓ Exported to '{filename}'[/green]")
    log_activity("EXPORT", filename)
MENU = """
[bold cyan]── COMPONENTS ──[/bold cyan]
  [bold]1.[/bold] Add Component
  [bold]2.[/bold] List All Components
  [bold]3.[/bold] List Low-Stock Components
  [bold]4.[/bold] Search Components
  [bold]5.[/bold] Update Stock
  [bold]6.[/bold] Delete Component
[bold cyan]── BOM ──[/bold cyan]
  [bold]7.[/bold] Create BOM
  [bold]8.[/bold] List BOMs
  [bold]9.[/bold] Verify BOM Against Inventory
[bold cyan]── OTHER ──[/bold cyan]
  [bold]10.[/bold] Dashboard
  [bold]11.[/bold] Export Inventory to CSV
  [bold]0.[/bold]  Exit
"""
def main():
    parser = argparse.ArgumentParser(description="BOM & Inventory Tracker")
    parser.add_argument("--demo", action="store_true", help="Load demo data on first run")
    args = parser.parse_args()
    data = load_data()
    if args.demo and not data["components"]:
        demo_components = {
            "R-001": {"name": "10kΩ Resistor", "category": "Resistor", "qty": 500, "unit": "pcs",
                      "min_stock": 50, "unit_cost": 0.5, "supplier": "Mouser", "location": "Bin-A1",
                      "notes": "1/4W", "added_on": "2024-01-01"},
            "C-001": {"name": "100uF Capacitor", "category": "Capacitor", "qty": 8, "unit": "pcs",
                      "min_stock": 20, "unit_cost": 2.5, "supplier": "Digi-Key", "location": "Bin-B2",
                      "notes": "25V electrolytic", "added_on": "2024-01-01"},
            "IC-001": {"name": "ATmega328P", "category": "Microcontroller", "qty": 15, "unit": "pcs",
                       "min_stock": 5, "unit_cost": 180.0, "supplier": "Mousse", "location": "Bin-C1",
                       "notes": "DIP-28", "added_on": "2024-01-01"},
            "LED-001": {"name": "5mm Red LED", "category": "LED", "qty": 0, "unit": "pcs",
                        "min_stock": 100, "unit_cost": 0.8, "supplier": "Rc limit", "location": "Bin-D3",
                        "notes": "", "added_on": "2024-01-01"},
            "CR-001": {"name": "Crystal 16MHz", "category": "Crystal", "qty": 30, "unit": "pcs",
                       "min_stock": 10, "unit_cost": 12.0, "supplier": "Digi-Key", "location": "Bin-E1",
                       "notes": "HC-49S package", "added_on": "2024-01-01"},
        }
        demo_boms = {
            "BOM-001": {
                "product": "Arduino-style Dev Board",
                "version": "v1.0",
                "items": [
                    {"part_id": "IC-001",  "qty_needed": 1},
                    {"part_id": "R-001",   "qty_needed": 5},
                    {"part_id": "C-001",   "qty_needed": 3},
                    {"part_id": "LED-001", "qty_needed": 2},
                    {"part_id": "CR-001",  "qty_needed": 1},
                ],
                "created_on": "2024-01-01"
            }
        }
        data["components"] = demo_components
        data["boms"] = demo_boms
        save_data(data)
        console.print("[green]✓ Demo data loaded![/green]\n")
    while True:
        dashboard(data)
        console.print(MENU)
        choice = Prompt.ask("[bold]Select option[/bold]", default="10").strip()
        if   choice == "1":  add_component(data)
        elif choice == "2":  list_components(data)
        elif choice == "3":  list_components(data, low_stock_only=True)
        elif choice == "4":  search_components(data)
        elif choice == "5":  update_stock(data)
        elif choice == "6":  delete_component(data)
        elif choice == "7":  create_bom(data)
        elif choice == "8":  list_boms(data)
        elif choice == "9":  verify_bom(data)
        elif choice == "10": pass
        elif choice == "11": export_inventory(data)
        elif choice == "0":
            console.print("\n[bold blue]Goodbye! 👋[/bold blue]")
            break
        else:
            console.print("[red]Invalid option.[/red]")
        console.print("\n" + "─" * 60 + "\n")
        input("Press Enter to continue...")
        console.clear()
if __name__ == "__main__":
    main()
