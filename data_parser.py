
import json
import re
from PyQt5.QtGui import QColor

class AvalonParser:
    @staticmethod
    def parse_log_block(log_text):
        """
        Parses a block of text containing the LOG...END structure.
        Returns the dictionary of data or None if parsing fails.
        """
        try:
            # Find the JSON content between LOG and END (or just braces)
            # The format seems to be: 
            # LOG
            # { ... }
            # END
            
            # Simple approach: find first '{' and last '}'
            start_idx = log_text.find('{')
            end_idx = log_text.rfind('}')
            
            if start_idx == -1 or end_idx == -1:
                return None
                
            json_str = log_text[start_idx : end_idx + 1]
            
            # The input contains 0x hex literals which are not valid JSON.
            # However, they are valid Python literals.
            import ast
            # Locate the dictionary part more precisely if needed, 
            # but provided example is wrapped in { ... } 
            
            # Using ast.literal_eval is safer than eval()
            data = ast.literal_eval(json_str)
            return data
        except Exception as e:
            print(f"Error parsing log: {e}")
            return None

    @staticmethod
    def get_color_for_temp(temp):
        """
        Returns a QColor based on temperature.
        Blue: <= 30
        Green: 70
        Yellow: 80
        Red: >= 90
        Interpolates in between.
        """
        # Define stops
        # (temp, (r, g, b))
        stops = [
            (30, (0, 0, 255)),    # Blue
            (70, (0, 255, 0)),    # Green
            (80, (255, 255, 0)),  # Yellow
            (90, (255, 0, 0))     # Red
        ]
        
        # Clamp temp to range
        if temp <= 30:
            return QColor(0, 0, 255)
        if temp >= 90:
            return QColor(255, 0, 0)
            
        # Find interval
        lower = stops[0]
        upper = stops[-1]
        
        for i in range(len(stops) - 1):
            if stops[i][0] <= temp <= stops[i+1][0]:
                lower = stops[i]
                upper = stops[i+1]
                break
                
        # Interpolate
        t_range = upper[0] - lower[0]
        factor = (temp - lower[0]) / t_range
        
        r = int(lower[1][0] + (upper[1][0] - lower[1][0]) * factor)
        g = int(lower[1][1] + (upper[1][1] - lower[1][1]) * factor)
        b = int(lower[1][2] + (upper[1][2] - lower[1][2]) * factor)
        
        return QColor(r, g, b)

