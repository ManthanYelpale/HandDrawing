import React, { useState, useRef } from 'react';
import { HandCanvas } from './components/HandCanvas';
import { Toolbar } from './components/Toolbar';

function App() {
  const [color, setColor] = useState('#000000');
  const clearRef = useRef(null);

  const handleClear = () => {
    if (clearRef.current) clearRef.current();
  };

  return (
    <div className="relative w-full h-full">
      <Toolbar
        selectedColor={color}
        onSelectColor={setColor}
        onClear={handleClear}
        isEraser={color === '#FFFFFF'}
      />

      <HandCanvas
        color={color}
        onClearRef={clearRef}
      />
    </div>
  );
}

export default App;
