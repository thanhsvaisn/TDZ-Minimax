"""Theme Manager - Quản lý theme và styling"""
from core.config import ColorScheme, FontScheme, Spacing, BorderRadius

class ThemeManager:
    """Quản lý theme và style cho UI"""
    
    @staticmethod
    def get_button_style(style_type="primary"):
        """Lấy style cho button"""
        styles = {
            "primary": {
                "fg_color": ColorScheme.COLOR_PRIMARY,
                "hover_color": ColorScheme.COLOR_PRIMARY_DARK,
                "text_color": "white",
                "border_width": 0,
                "corner_radius": BorderRadius.MD
            },
            "success": {
                "fg_color": ColorScheme.COLOR_SUCCESS,
                "hover_color": ColorScheme.COLOR_ACCENT_3,
                "text_color": "white",
                "border_width": 0,
                "corner_radius": BorderRadius.MD
            },
            "error": {
                "fg_color": ColorScheme.COLOR_ERROR,
                "hover_color": "#DC2626",
                "text_color": "white",
                "border_width": 0,
                "corner_radius": BorderRadius.MD
            },
            "warning": {
                "fg_color": ColorScheme.COLOR_WARNING,
                "hover_color": "#D97706",
                "text_color": "white",
                "border_width": 0,
                "corner_radius": BorderRadius.MD
            },
            "secondary": {
                "fg_color": ColorScheme.COLOR_BG_LIGHTER,
                "hover_color": ColorScheme.COLOR_BG_HOVER,
                "text_color": ColorScheme.TEXT_COLOR,
                "border_width": 1,
                "border_color": ColorScheme.BORDER_COLOR,
                "corner_radius": BorderRadius.MD
            },
            "ghost": {
                "fg_color": "transparent",
                "hover_color": ColorScheme.COLOR_BG_LIGHTER,
                "text_color": ColorScheme.TEXT_SECONDARY,
                "border_width": 0,
                "corner_radius": BorderRadius.MD
            }
        }
        return styles.get(style_type, styles["primary"])
    
    @staticmethod
    def get_input_style():
        """Lấy style cho input field"""
        return {
            "fg_color": ColorScheme.COLOR_BG_DARK,
            "text_color": ColorScheme.TEXT_COLOR,
            "border_color": ColorScheme.BORDER_COLOR,
            "border_width": 1,
            "corner_radius": BorderRadius.MD,
            "height": 36,
            "font": (FontScheme.FONT_PRIMARY, FontScheme.SIZE_BASE)
        }
    
    @staticmethod
    def get_card_style():
        """Lấy style cho card"""
        return {
            "fg_color": ColorScheme.COLOR_BG_LIGHTER,
            "corner_radius": BorderRadius.LG,
            "border_width": 1,
            "border_color": ColorScheme.BORDER_COLOR
        }
    
    @staticmethod
    def get_label_style(size="base", weight="normal"):
        """Lấy style cho label"""
        sizes = {
            "3xl": FontScheme.SIZE_3XL,
            "xl": FontScheme.SIZE_XL,
            "lg": FontScheme.SIZE_LG,
            "base": FontScheme.SIZE_BASE,
            "sm": FontScheme.SIZE_SM
        }
        return {
            "font": (FontScheme.FONT_PRIMARY, sizes.get(size, FontScheme.SIZE_BASE), weight),
            "text_color": ColorScheme.TEXT_COLOR
        }
