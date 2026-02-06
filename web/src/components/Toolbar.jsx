import React from 'react';
import { clsx } from 'clsx';
import { Eraser, Trash2 } from 'lucide-react';

const COLORS = [
    { id: 'BLACK', value: '#000000' },
    { id: 'RED', value: '#FF0000' },
    { id: 'ORANGE', value: '#FFA500' },
    { id: 'YELLOW', value: '#FFFF00' },
    { id: 'GREEN', value: '#00FF00' },
    { id: 'BLUE', value: '#0000FF' },
    { id: 'PURPLE', value: '#800080' },
    { id: 'PINK', value: '#FFC0CB' },
];

export function Toolbar({ selectedColor, onSelectColor, onClear, isEraser }) {
    return (
        <div className="fixed top-4 left-1/2 -translate-x-1/2 bg-white/90 backdrop-blur-sm shadow-xl rounded-full px-6 py-3 flex items-center gap-4 border border-gray-200 z-50 transition-all hover:scale-105">
            {/* Clear Button */}
            <button
                onClick={onClear}
                className="p-3 rounded-full hover:bg-red-100 text-red-500 transition-colors"
                title="Clear Canvas"
            >
                <Trash2 size={24} />
            </button>

            <div className="w-px h-8 bg-gray-300 mx-2" />

            {/* Colors */}
            <div className="flex items-center gap-3">
                {COLORS.map((color) => (
                    <button
                        key={color.id}
                        onClick={() => onSelectColor(color.value)}
                        className={clsx(
                            "w-10 h-10 rounded-full border-2 transition-transform hover:scale-110",
                            selectedColor === color.value && !isEraser
                                ? "border-gray-900 scale-110 shadow-md"
                                : "border-transparent"
                        )}
                        style={{ backgroundColor: color.value }}
                        title={color.id}
                    />
                ))}
            </div>

            <div className="w-px h-8 bg-gray-300 mx-2" />

            {/* Eraser */}
            <button
                onClick={() => onSelectColor('#FFFFFF')} // White for eraser
                className={clsx(
                    "p-3 rounded-full transition-colors",
                    isEraser ? "bg-gray-200 text-gray-900" : "hover:bg-gray-100 text-gray-500"
                )}
                title="Eraser"
            >
                <Eraser size={24} />
            </button>
        </div>
    );
}
