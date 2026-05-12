import { useState } from "react";
import { RadarPage } from "./pages/RadarPage";
import { SymbolPage } from "./pages/SymbolPage";

export default function App() {
  const [selectedSymbol, setSelectedSymbol] = useState<string | null>(null);

  return selectedSymbol ? (
    <SymbolPage symbol={selectedSymbol} onBack={() => setSelectedSymbol(null)} />
  ) : (
    <RadarPage onSelect={setSelectedSymbol} />
  );
}
