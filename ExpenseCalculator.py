import sys
import json
import uuid
from enum import Enum
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTreeWidget, QTreeWidgetItem, QDialog, 
                             QFormLayout, QLineEdit, QComboBox, QDialogButtonBox, 
                             QMenu, QGraphicsView, QGraphicsScene, QGraphicsItem, 
                             QGraphicsDropShadowEffect, QLabel, QSplitter, 
                             QAbstractItemView, QToolBar, QFileDialog, 
                             QMessageBox, QInputDialog, QFrame,QGraphicsObject)
from PyQt6.QtCore import Qt, QMimeData, QRectF, QPointF
from PyQt6.QtGui import QAction, QPen, QBrush, QColor, QFont, QPainter, QPainterPath, QLinearGradient, QPixmap, QIcon

# --- Design Tokens ---
COLOR_BG_MAIN = "#FFFFFF"
COLOR_BG_PANEL = "#F5F5F7"
COLOR_ACCENT = "#98c379"
COLOR_TEXT_MAIN = "#1D1D1F"
COLOR_TEXT_SEC = "#86868B"
COLOR_CARD_BG = "#FFFFFF"
BORDER_RADIUS = 12

FONT_FAMILY = "Segoe UI" if sys.platform == "win32" else "Helvetica Neue"

STYLESHEET = f"""
    QMainWindow {{ background-color: {COLOR_BG_MAIN}; }}
    QWidget {{ font-family: "{FONT_FAMILY}"; font-size: 13px; color: {COLOR_TEXT_MAIN}; outline: none; }}
    
    /* Kill Focus Rect globally */
    *:focus {{ outline: none; border: none; }}
    
    /* --- Tree Widget (Library) --- */
    QTreeWidget {{ 
        border: none; 
        outline: none; 
        background-color: {COLOR_BG_PANEL};
    }}
    QTreeWidget::item, QTreeWidget::branch {{ 
        border: none; 
        outline: none; 
    }}
    QTreeWidget::item:selected, QTreeWidget::item:focus {{ 
        background-color: transparent; 
        color: {COLOR_TEXT_MAIN}; 
        border: none; 
        outline: none; 
    }}

    /* --- Buttons (Dialogs) --- */
    QPushButton {{
        background-color: {COLOR_ACCENT}; 
        color: white; 
        border-radius: 6px; 
        padding: 6px 15px; 
        font-weight: bold;
        border: none;
    }}
    QPushButton:hover {{ background-color: #82a866; }}
    QPushButton:pressed {{ background-color: #6e8f55; }}

    /* --- ComboBox (Dropdown) --- */
    QComboBox {{
        border: 1px solid transparent; 
        border-radius: 8px; 
        padding: 8px; 
        background-color: #F2F2F7;
        selection-background-color: {COLOR_ACCENT};
    }}
    /* Hide the arrow button completely */
    QComboBox::drop-down {{
        border: none;
        width: 0px;
    }}
    QComboBox::down-arrow {{
        image: none;
    }}
    
    /* --- Toolbar --- */
    QToolBar {{ 
        background: {COLOR_BG_MAIN}; 
        border-bottom: 1px solid #E5E5EA; 
        padding: 10px; 
        spacing: 15px; 
    }}
    QToolButton {{ 
        background-color: transparent; 
        color: {COLOR_ACCENT}; 
        font-weight: bold; 
        border-radius: 6px; 
        padding: 6px 12px; 
    }}
    QToolButton:hover {{ background-color: #E5E5EA; }}

    /* --- Tree / List Panel --- */
    QTreeWidget {{ 
        background-color: {COLOR_BG_PANEL}; 
        border: none; 
        padding: 10px;
        outline: none;
    }}
    QTreeWidget::item {{ 
        padding: 8px; 
        margin-bottom: 4px;
        border-radius: 8px;
        color: {COLOR_TEXT_MAIN};
    }}
    QTreeWidget {{
        outline: 0; /* Removes the focus dotted line/frame */
    }}
    /* completely invisible selection */
    QTreeWidget::item:selected {{ 
        background-color: transparent; 
        color: {COLOR_TEXT_MAIN}; 
        border: none;
        outline: none;
    }}
    QTreeWidget::item:selected:active {{
        background-color: transparent;
        color: {COLOR_TEXT_MAIN};
        border: none;
        outline: none;
    }}
    QTreeWidget::item:hover {{ 
        background-color: #F2F2F7; /* Subtle hover only */
        border-radius: 8px;
    }}

    /* --- Canvas --- */
    QGraphicsView {{ 
        background-color: {COLOR_BG_MAIN}; 
        border: none; 
    }}

    /* --- Dialogs --- */
    QDialog {{ background-color: {COLOR_BG_MAIN}; }}
    QLineEdit, QComboBox, QSpinBox {{ 
        background-color: #F2F2F7; 
        border: 1px solid transparent; 
        border-radius: 8px; 
        padding: 8px; 
        font-size: 13px;
    }}
    QLineEdit:focus {{ 
        background-color: #FFFFFF; 
        border: 2px solid {COLOR_ACCENT}; 
    }}
    QLabel {{ color: {COLOR_TEXT_MAIN}; }}
    
    /* --- Splitter --- */
    QSplitter::handle {{ background-color: #E5E5EA; width: 1px; }}
"""

class Frequency(Enum):
    ONE_TIME = ("One Time", 1)
    DAILY = ("Daily", 365)
    WEEKLY = ("Weekly", 52)
    MONTHLY = ("Monthly", 12)
    YEARLY = ("Yearly", 1)

    def __init__(self, label, multiplier):
        self.label = label
        self.multiplier = multiplier

    @staticmethod
    def from_label(label):
        for freq in Frequency:
            if freq.label == label:
                return freq
        return Frequency.ONE_TIME

# --- Data Structures ---

class TreeItemType(Enum):
    EVENT = "event"
    BUNDLE = "bundle"

class DataManager:
    @staticmethod
    def tree_to_dict(tree_widget):
        root = tree_widget.invisibleRootItem()
        return DataManager._item_to_list(root)

    @staticmethod
    def _item_to_list(parent_item):
        children_data = []
        for i in range(parent_item.childCount()):
            item = parent_item.child(i)
            data = item.data(0, Qt.ItemDataRole.UserRole)
            node = {
                "id": data.get("id"),
                "type": data.get("type"),
                "name": data.get("name"),
                "children": DataManager._item_to_list(item)
            }
            if data.get("type") == TreeItemType.EVENT.value:
                node["expense"] = data.get("expense")
                node["frequency"] = data.get("frequency")
                node["times"] = data.get("times", 1)
            children_data.append(node)
        return children_data

# --- Modern Components ---

class ModernTreeWidget(QTreeWidget):
    def __init__(self, save_callback):
        super().__init__()
        # Disable visual focus entirely
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.save_callback = save_callback
        self.setHeaderHidden(True)
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setIndentation(15)
        # Remove dotted lines for cleaner look
        self.setRootIsDecorated(True)
        self.setUniformRowHeights(False)

    def mimeData(self, items):
        mime = super().mimeData(items)
        if items:
            item = items[0]
            data = item.data(0, Qt.ItemDataRole.UserRole)
            mime.setText(data['id']) 
        return mime

    def dropEvent(self, event):
        super().dropEvent(event)
        self.expandAll()
        self.save_callback()

class SmartInput(QLineEdit):
    """
    A specific input that shows 2 decimals when idle, 
    but reveals full precision when clicked/focused.
    """
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.raw_text = text # Store the high-precision string
        self.format_display()

    def focusInEvent(self, event):
        # On click: Show the raw, accurate text
        self.setText(self.raw_text)
        super().focusInEvent(event)

    def focusOutEvent(self, event):
        # On leave: Save the edit, then format for display
        self.raw_text = self.text()
        self.format_display()
        super().focusOutEvent(event)

    def format_display(self):
        try:
            # Try to format as a number
            val = float(self.raw_text)
            self.setText(f"{val:.2f}")
        except ValueError:
            # If it's a fraction (e.g. 1/3) or text, keep as is
            self.setText(self.raw_text)

    def get_actual_value(self):
        # Always use this to get data!
        if self.hasFocus():
            return self.text()
        return self.raw_text

class ModernEventDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Item")
        self.setMinimumWidth(350)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Header
        title = QLabel("Event Details")
        title.setFont(QFont(FONT_FAMILY, 16, QFont.Weight.Bold))
        layout.addWidget(title)
        
        form = QFormLayout()
        form.setSpacing(10)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("")
        
        self.expense_input = SmartInput()
        self.expense_input.setPlaceholderText("0.00") 
        
        self.times_input = SmartInput()
        self.times_input.setText("1")
        self.times_input.setPlaceholderText("") # 1, 0.5, 1/3
        
        self.freq_input = QComboBox()
        for freq in Frequency:
            self.freq_input.addItem(freq.label)
            
        if data:
            self.name_input.setText(data.get("name", ""))
            
            # Use raw string conversion for full precision
            # The SmartInput logic will handle the formatting automatically
            self.expense_input.raw_text = str(data.get("expense", 0))
            self.expense_input.format_display()
            
            self.times_input.raw_text = str(data.get("times", 1))
            self.times_input.format_display()
            
            self.freq_input.setCurrentText(data.get("frequency", "One Time"))
            
        form.addRow(QLabel("Name"), self.name_input)
        form.addRow(QLabel("Cost ($)"), self.expense_input)
        form.addRow(QLabel("Times"), self.times_input)
        form.addRow(QLabel("Frequency"), self.freq_input)
        
        layout.addLayout(form)
        
        # Spacer
        layout.addStretch()
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        
        # Style OK button (Green)
        btn_ok = buttons.button(QDialogButtonBox.StandardButton.Ok)
        btn_ok.setStyleSheet(f"background-color: {COLOR_ACCENT}; color: white; border-radius: 6px; padding: 6px 15px;")
        
        # Style Cancel button (Gray)
        btn_cancel = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        btn_cancel.setStyleSheet("background-color: #E5E5EA; color: #1D1D1F; border-radius: 6px; padding: 6px 15px;")

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        # Use .get_actual_value() instead of .text()
        try:
            cost = float(self.expense_input.get_actual_value())
        except ValueError:
            cost = 0.0
            
        t_str = self.times_input.get_actual_value()
        try:
            if '/' in t_str:
                num, den = t_str.split('/')
                times_val = float(num) / float(den)
            else:
                times_val = float(t_str)
        except ValueError:
            times_val = 1.0

        return {
            "name": self.name_input.text(),
            "expense": cost,
            "times": times_val,
            "frequency": self.freq_input.currentText()
        }

# --- Canvas Node (The "Card" Look) ---

import math 
from PyQt6.QtCore import QObject, QPropertyAnimation, pyqtProperty, QEasingCurve

class SatelliteNode(QGraphicsObject):
    """Small floating node shown when hovering a bundle"""
    def __init__(self, name, cost, parent_item, angle, radius=110):
        super().__init__(parent_item)
        
        self.name = name
        self.cost = cost
        self.width = 120
        self.height = 40
        
        # Calculate position
        rad = math.radians(angle)
        center_x, center_y = 90, 35
        self.final_x = center_x + math.cos(rad) * radius - (self.width/2)
        self.final_y = center_y + math.sin(rad) * radius - (self.height/2)
        self.setPos(self.final_x, self.final_y)
        
        # Initial State
        self.setOpacity(0)
        self.setZValue(101) # Ensure satellites are always above the parent (100)
        self.setTransformOriginPoint(self.width/2, self.height/2)
        self.setScale(0.1)
        
        # Animation (Use built-in "scale" property of QGraphicsObject)
        self.anim = QPropertyAnimation(self, b"scale")
        self.anim.setDuration(200) # Quick 200ms
        self.anim.setStartValue(0.1)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.Type.OutBack) # Bouncy pop effect
        self.anim.start()
        
        # Fade in separately (Use built-in "opacity" property)
        self.fade_anim = QPropertyAnimation(self, b"opacity")
        self.fade_anim.setDuration(150)
        self.fade_anim.setStartValue(0)
        self.fade_anim.setEndValue(0.95)
        self.fade_anim.start()

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint(self, painter, option, widget):
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width, self.height, 6, 6)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Style
        painter.setPen(QPen(QColor("#E5E5EA"), 1))
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawPath(path)
        
        # Text
        painter.setPen(QColor(COLOR_TEXT_MAIN))
        painter.setFont(QFont(FONT_FAMILY, 8, QFont.Weight.Bold))
        painter.drawText(QRectF(5, 5, self.width-10, 15), Qt.AlignmentFlag.AlignLeft, self.name)
        
        painter.setPen(QColor(COLOR_ACCENT))
        painter.setFont(QFont(FONT_FAMILY, 8))
        painter.drawText(QRectF(5, 20, self.width-10, 15), Qt.AlignmentFlag.AlignLeft, f"${self.cost:,.0f}")

class ModernNodeItem(QGraphicsItem):
    def __init__(self, name, yearly_cost, x, y, children_data=None, source_data=None):
        super().__init__()
        self.name = name
        self.cost = yearly_cost
        self.children_data = children_data or [] 
        self.source_data = source_data # Store original data for saving
        self.satellites = []
        
        self.width = 180
        self.height = 70
        self.setPos(x, y)
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable | 
                      QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setAcceptHoverEvents(True) # Enable Hover
        
        # Soft shadow
        self.shadow = QGraphicsDropShadowEffect()
        self.shadow.setBlurRadius(20)
        self.shadow.setColor(QColor(0, 0, 0, 30))
        self.shadow.setOffset(0, 5)
        self.setGraphicsEffect(self.shadow)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def clear_satellites(self):
        for sat in self.satellites:
            sat.setParentItem(None)
            if self.scene():
                self.scene().removeItem(sat)
        self.satellites.clear()

    def hoverEnterEvent(self, event):
        # 1. Bring to Front
        self.setZValue(100)
        
        if not self.children_data or self.satellites:
            return
            
        # Spawn satellites
        step = 360 / max(len(self.children_data), 1)
        for i, child in enumerate(self.children_data):
            c_cost = child.get('expense', 0)
            sat = SatelliteNode(child.get('name', '?'), c_cost, self, i * step)
            self.satellites.append(sat)
            
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        # Reset Z-Value so it doesn't get stuck on top forever
        self.setZValue(0)
        self.clear_satellites()
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        # Bring to front on click
        self.setZValue(100)
        # Fix Ghosting: Clear satellites immediately on click/drag start
        self.clear_satellites()
        super().mousePressEvent(event)

    def paint(self, painter, option, widget):
        # 1. Background Card
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width, self.height, BORDER_RADIUS, BORDER_RADIUS)
        
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Selection highlight
        if self.isSelected():
            painter.setPen(QPen(QColor(COLOR_ACCENT), 2))
        else:
            painter.setPen(Qt.PenStyle.NoPen)
            
        painter.setBrush(QColor(COLOR_CARD_BG))
        painter.drawPath(path)

        # 2. Text (Name)
        painter.setPen(QColor(COLOR_TEXT_MAIN))
        name_font = QFont(FONT_FAMILY, 10, QFont.Weight.Bold)
        painter.setFont(name_font)
        painter.drawText(QRectF(15, 12, self.width-30, 20), Qt.AlignmentFlag.AlignLeft, self.name)
        
        # 3. Text (Cost)
        painter.setPen(QColor(COLOR_ACCENT)) # Blue text for money
        cost_font = QFont(FONT_FAMILY, 12, QFont.Weight.Normal)
        painter.setFont(cost_font)
        cost_str = f"${self.cost:,.2f}"
        painter.drawText(QRectF(15, 38, self.width-30, 25), Qt.AlignmentFlag.AlignLeft, cost_str)
        
        # 4. Label "per year"
        painter.setPen(QColor(COLOR_TEXT_SEC))
        sub_font = QFont(FONT_FAMILY, 8)
        painter.setFont(sub_font)
        painter.drawText(QRectF(15, 42, self.width-30, 25), Qt.AlignmentFlag.AlignRight, "/ yr")

class ModernCanvasView(QGraphicsView):
    def __init__(self, tree_widget, status_callback):
        super().__init__()
        self.tree = tree_widget
        self.status_callback = status_callback
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setAcceptDrops(True)
        # Expand canvas to -50k to +50k
        self.setSceneRect(-50000, -50000, 100000, 100000)
        
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        
        # Enable Left-Click Drag Selection (Rubber Band)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        
        self._pan = False
        self._pan_start = None

        # Dot Grid Background (Subtle)
        self.setBackgroundBrush(QBrush(QColor(COLOR_BG_MAIN)))
    
    def calculate_single_item_cost(self, item):
        """Helper to get cost of a single child for the hover display"""
        # Simply reuse the recursive calculator
        return self.calculate_cost_recursive(item)

    def drawBackground(self, painter, rect):
        super().drawBackground(painter, rect)
        # Optional: Draw subtle grid dots
        painter.setPen(QColor("#E5E5EA"))
        
        # Optimized grid drawing for large scenes
        left = int(rect.left()) - (int(rect.left()) % 30)
        top = int(rect.top()) - (int(rect.top()) % 30)
        
        points = []
        for x in range(left, int(rect.right()), 30):
            for y in range(top, int(rect.bottom()), 30):
                points.append(QPointF(x, y))
        
        painter.drawPoints(points)

    def dragEnterEvent(self, event):
        # Accept internal text (tree items) OR external files (urls)
        if event.mimeData().hasText() or event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        event.accept()

    def dropEvent(self, event):
        # 1. Handle File Drops (JSON)
        if event.mimeData().hasUrls():
            files = [u.toLocalFile() for u in event.mimeData().urls()]
            if files and files[0].endswith('.json'):
                # Call load_from_path on the main window
                self.window().load_from_path(files[0])
            return

        # 2. Handle Tree Item Drops
        uid = event.mimeData().text()
        pos = self.mapToScene(event.position().toPoint())
        
        root = self.tree.invisibleRootItem()
        target_item = self.find_item_by_id(root, uid)
        
        if target_item:
            data = target_item.data(0, Qt.ItemDataRole.UserRole)
            name = data.get("name", "Unknown")
            cost = self.calculate_cost_recursive(target_item)
            
            # Extract children data if it's a bundle
            c_data = []
            if data['type'] == TreeItemType.BUNDLE.value:
                # We need to get the children items from the tree logic
                for i in range(target_item.childCount()):
                    child_item = target_item.child(i)
                    child_node = child_item.data(0, Qt.ItemDataRole.UserRole)
                    child_node['expense'] = self.calculate_single_item_cost(child_item) 
                    c_data.append(child_node)

            node = ModernNodeItem(name, cost, pos.x(), pos.y(), children_data=c_data, source_data=data)
            self.scene.addItem(node)
            self.recalculate_total()
    
    def find_item_by_id(self, parent, uid):
        for i in range(parent.childCount()):
            child = parent.child(i)
            data = child.data(0, Qt.ItemDataRole.UserRole)
            if data['id'] == uid:
                return child
            found = self.find_item_by_id(child, uid)
            if found: return found
        return None

    def calculate_cost_recursive(self, item):
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if data['type'] == TreeItemType.EVENT.value:
            freq = Frequency.from_label(data['frequency'])
            times = data.get('times', 1)
            return data['expense'] * times * freq.multiplier
        elif data['type'] == TreeItemType.BUNDLE.value:
            total = 0
            for i in range(item.childCount()):
                total += self.calculate_cost_recursive(item.child(i))
            return total
        return 0

    def recalculate_total(self):
        total = 0
        for item in self.scene.items():
            if isinstance(item, ModernNodeItem):
                total += item.cost
        self.status_callback(total)

    # --- Pan & Zoom ---

    def wheelEvent(self, event):
        zoom_in_factor = 1.15
        zoom_out_factor = 1 / zoom_in_factor
        if event.angleDelta().y() > 0:
            self.scale(zoom_in_factor, zoom_in_factor)
        else:
            self.scale(zoom_out_factor, zoom_out_factor)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            self._pan = True
            self._pan_start = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._pan:
            delta = event.pos() - self._pan_start
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - delta.y())
            self._pan_start = event.pos()
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            self._pan = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
        else:
            super().mouseReleaseEvent(event)
            # If items are selected and we released left click, assume a move occurred.
            # Trigger recalculate to mark as dirty.
            if self.scene.selectedItems():
                self.recalculate_total()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete or event.key() == Qt.Key.Key_Backspace:
            for item in self.scene.selectedItems():
                self.scene.removeItem(item)
            self.recalculate_total()


# --- Main Window ---

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_file = None
        self.setWindowTitle("Expense Designer")
        self.resize(1200, 800)
        self.setStyleSheet(STYLESHEET)
        
        # Enable Window-level Drag & Drop
        self.setAcceptDrops(True)
        
        self._create_toolbar()
        
        # Main Layout
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(1)
        
        # Left Panel (Sidebar)
        left_widget = QWidget()
        left_widget.setStyleSheet(f"background-color: {COLOR_BG_PANEL};")
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 10, 0, 0)
        
        # Label for "Library"
        lbl_lib = QLabel("  Library")
        lbl_lib.setFont(QFont(FONT_FAMILY, 10, QFont.Weight.Bold))
        lbl_lib.setStyleSheet(f"color: {COLOR_TEXT_SEC}; padding-left: 10px; margin-bottom: 5px;")
        left_layout.addWidget(lbl_lib)

        self.unsaved_changes = False
        # Connect to mark_dirty instead of auto_save
        self.tree = ModernTreeWidget(self.mark_dirty)
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.open_menu)
        
        # Enable Single Click Expansion & Icon Updates
        self.tree.setExpandsOnDoubleClick(False)
        self.tree.itemClicked.connect(self.on_tree_click)
        self.tree.itemExpanded.connect(self.update_item_display)
        self.tree.itemCollapsed.connect(self.update_item_display)
        
        left_layout.addWidget(self.tree)
        
        # Right Panel (Canvas + Total)
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0,0,0,0)
        right_layout.setSpacing(0)
        
        # Floating-style total label
        self.total_container = QFrame()
        self.total_container.setStyleSheet(f"background-color: {COLOR_BG_MAIN}; border: none;")
        tc_layout = QHBoxLayout(self.total_container)
        tc_layout.setContentsMargins(30, 20, 30, 20)

        # State tracking: 0=Yearly, 1=Monthly, 2=Daily
        self.forecast_mode = 0  
        self.current_raw_total = 0.0
        
        self.lbl_title = QLabel("Yearly Forecast")
        self.lbl_title.setFont(QFont(FONT_FAMILY, 30, QFont.Weight.Bold))
        self.lbl_title.setCursor(Qt.CursorShape.PointingHandCursor)
        # Enable click handling on the label
        self.lbl_title.mousePressEvent = self.cycle_forecast_mode
        
        self.total_label = QLabel("$0.00")
        self.total_label.setFont(QFont(FONT_FAMILY, 30, QFont.Weight.Light))
        self.total_label.setStyleSheet(f"color: {COLOR_ACCENT};")
        
        tc_layout.addWidget(self.lbl_title)
        tc_layout.addStretch()
        tc_layout.addWidget(self.total_label)
        
        self.canvas = ModernCanvasView(self.tree, self.update_total_display)
        
        right_layout.addWidget(self.total_container)
        right_layout.addWidget(self.canvas)
        
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([300, 900])
        splitter.setCollapsible(0, False)
        
        main_layout.addWidget(splitter)
        
    def _create_toolbar(self):
        toolbar = QToolBar()
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # Add Actions
        actions = [
            ("New", self.new_file),
            ("Open", self.open_file),
            ("Save", self.save_file_manual)
        ]
        
        for name, func in actions:
            btn = QAction(name, self)
            btn.triggered.connect(func)
            toolbar.addAction(btn)

    # --- Logic ---

    def create_tree_item(self, data, parent=None):
        item = QTreeWidgetItem(parent if parent else self.tree)
        if 'times' not in data: data['times'] = 1
        item.setData(0, Qt.ItemDataRole.UserRole, data)
        
        if data['type'] == TreeItemType.BUNDLE.value:
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsDropEnabled)
            item.setExpanded(True)
        else:
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsDropEnabled)
            
        # Update display AFTER setting expansion so the icon is correct
        self.update_item_display(item)
        return item

    def on_tree_click(self, item, column):
        """Handle single click expansion"""
        if item.childCount() > 0: 
            item.setExpanded(not item.isExpanded())

    def update_item_display(self, item):
        data = item.data(0, Qt.ItemDataRole.UserRole)
        name = data.get("name", "Untitled")
        
        if data['type'] == TreeItemType.BUNDLE.value:
            # Generate +/- icon
            pix = QPixmap(16, 16)
            pix.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pix)
            painter.setPen(QPen(QColor(COLOR_TEXT_SEC), 2))
            
            # Always draw horizontal line (Minus)
            painter.drawLine(2, 8, 14, 8) 
            
            # If collapsed, draw vertical line to make it a Plus
            if not item.isExpanded():
                painter.drawLine(8, 2, 8, 14)
                
            painter.end()
            
            item.setIcon(0, QIcon(pix)) 
            item.setText(0, f"  {name}")
            
            # Style override for bundles
            font = QFont(FONT_FAMILY, 10, QFont.Weight.Bold)
            item.setFont(0, font)
        else:
            item.setIcon(0, QIcon()) # Clear icon for events
            # Clean formatted text
            times = data.get('times', 1)
            t_str = f"{times:.2f} x " if times != 1 else ""
            exp = data.get('expense', 0)
            freq = data.get('frequency', '')
            
            item.setText(0, f"{name}  —  ${exp:,.0f} ({t_str}{freq})")
            font = QFont(FONT_FAMILY, 10)
            item.setFont(0, font)

    def open_menu(self, position):
        menu = QMenu()
        menu.setStyleSheet(f"""
            QMenu {{ background-color: {COLOR_BG_MAIN}; border: 1px solid #E5E5EA; border-radius: 8px; padding: 5px; }}
            QMenu::item {{ padding: 6px 20px; border-radius: 4px; color: {COLOR_TEXT_MAIN}; }}
            QMenu::item:selected {{ background-color: {COLOR_ACCENT}; color: white; }}
        """)
        
        act_add_event = menu.addAction("New Event")
        act_add_bundle = menu.addAction("New Bundle")
        menu.addSeparator()
        
        item = self.tree.itemAt(position)
        act_edit = menu.addAction("Edit") if item else None
        act_del = menu.addAction("Delete") if item else None
        
        action = menu.exec(self.tree.mapToGlobal(position))
        if action is None: return
            
        parent = item if (item and item.data(0, Qt.ItemDataRole.UserRole)['type'] == TreeItemType.BUNDLE.value) else item.parent() if item else None
        
        if action == act_add_event:
            self.add_event(parent)
        elif action == act_add_bundle:
            self.add_bundle(parent)
        elif act_edit and action == act_edit:
            self.edit_item(item)
        elif act_del and action == act_del:
            (item.parent() or self.tree.invisibleRootItem()).removeChild(item)
            self.mark_dirty()

    def add_event(self, parent):
        dialog = ModernEventDialog(self)
        if dialog.exec():
            raw = dialog.get_data()
            data = {"id": str(uuid.uuid4()), "type": TreeItemType.EVENT.value, **raw}
            self.create_tree_item(data, parent)
            self.mark_dirty()

    def add_bundle(self, parent):
        name, ok = QInputDialog.getText(self, "New Group", "Group Name:")
        if ok and name:
            data = {"id": str(uuid.uuid4()), "type": TreeItemType.BUNDLE.value, "name": name}
            self.create_tree_item(data, parent)
            self.mark_dirty()

    def edit_item(self, item):
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if data['type'] == TreeItemType.EVENT.value:
            dialog = ModernEventDialog(self, data)
            if dialog.exec():
                new_raw = dialog.get_data()
                data.update(new_raw)
                item.setData(0, Qt.ItemDataRole.UserRole, data)
                self.update_item_display(item)
                self.mark_dirty()
        else:
            name, ok = QInputDialog.getText(self, "Edit Group", "Group Name:", text=data['name'])
            if ok:
                data['name'] = name
                item.setData(0, Qt.ItemDataRole.UserRole, data)
                self.update_item_display(item)
                self.mark_dirty()

    # --- File I/O ---
    def new_file(self):
        self.tree.clear()
        self.canvas.scene.clear()
        self.current_file = None
        self.setWindowTitle("Expense Designer - Untitled")
        self.update_total_display(0)

    def save_file_manual(self):
        self.save_data()

    def mark_dirty(self):
        self.unsaved_changes = True
        title = f"Expense Designer - {self.current_file or 'Untitled'} *"
        self.setWindowTitle(title)

    def save_data(self):
        # 1. Capture Library
        library_data = DataManager.tree_to_dict(self.tree)
        
        # 2. Capture Canvas
        canvas_data = []
        for item in self.canvas.scene.items():
            if isinstance(item, ModernNodeItem):
                canvas_data.append({
                    "x": item.x(),
                    "y": item.y(),
                    "name": item.name,
                    "cost": item.cost,
                    "children_data": item.children_data,
                    "source_data": getattr(item, "source_data", None)
                })

        final_payload = {
            "version": "2.0",
            "library": library_data,
            "canvas": canvas_data
        }

        # If no file is set, ask user where to save
        if not self.current_file:
            path, _ = QFileDialog.getSaveFileName(self, "Save File", "", "JSON Files (*.json)")
            if not path: return False # User cancelled
            self.current_file = path

        try:
            with open(self.current_file, 'w') as f:
                json.dump(final_payload, f, indent=2)
            
            # Reset dirty state
            self.unsaved_changes = False
            self.setWindowTitle(f"Expense Designer - {self.current_file}")
            return True
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Save failed: {e}")
            return False

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open File", "", "JSON Files (*.json)")
        if path:
            self.load_from_path(path)

    def populate_tree_recursive(self, data_list, parent_item):
        for node in data_list:
            item = self.create_tree_item(node, parent_item)
            if "children" in node and node["children"]:
                self.populate_tree_recursive(node["children"], item)

    def cycle_forecast_mode(self, event):
        # Cycle between 0, 1, 2
        self.forecast_mode = (self.forecast_mode + 1) % 3
        # Refresh display using the stored yearly total
        self.update_total_display(self.current_raw_total)

    def update_total_display(self, total):
        # Mark as dirty since visual content (or value) changed
        self.mark_dirty()

        # Always store the raw yearly total so we can switch modes without data loss
        self.current_raw_total = total
        
        modes = [
            ("Yearly Forecast", 1),
            ("Monthly Forecast", 12),
            ("Daily Forecast", 365)
        ]
        
        title, divisor = modes[self.forecast_mode]
        display_val = total / divisor
        
        self.lbl_title.setText(title)
        self.total_label.setText(f"${display_val:,.2f}")

    # --- Window Drag & Drop ---
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if files and files[0].endswith('.json'):
            self.load_from_path(files[0])
            
    def load_from_path(self, path):
        try:
            with open(path, 'r') as f:
                data = json.load(f)
            
            self.tree.clear()
            self.canvas.scene.clear()
            
            # Handle Legacy Format (List) vs New Format (Dict)
            if isinstance(data, list):
                self.populate_tree_recursive(data, None)
            elif isinstance(data, dict):
                # Load Library
                self.populate_tree_recursive(data.get("library", []), None)
                
                # Load Canvas
                for node_data in data.get("canvas", []):
                    item = ModernNodeItem(
                        node_data["name"],
                        node_data["cost"],
                        node_data["x"],
                        node_data["y"],
                        node_data.get("children_data"),
                        node_data.get("source_data")
                    )
                    self.canvas.scene.addItem(item)
                
                self.canvas.recalculate_total()

            self.current_file = path
            self.unsaved_changes = False
            self.setWindowTitle(f"Expense Designer - {path}")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not open file: {e}")

    def closeEvent(self, event):
        if self.unsaved_changes:
            reply = QMessageBox.question(
                self, 
                "Unsaved Changes", 
                "You have unsaved changes. Do you want to save them?", 
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel
            )
            
            if reply == QMessageBox.StandardButton.Cancel:
                event.ignore() # Do not close
                return
            
            if reply == QMessageBox.StandardButton.Yes:
                if self.save_data():
                    event.accept() # Save success, close
                else:
                    event.ignore() # Save failed/cancelled, do not close
                return

        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = MainWindow()
    window.show()
    sys.exit(app.exec())