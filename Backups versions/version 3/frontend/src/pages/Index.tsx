import { useState, useRef, useCallback } from "react";
import { Upload, FileSpreadsheet, Download, X, Loader2 } from "lucide-react";

const API_URL = "http://localhost:8000/api/v1/process-salary";

interface UploadedFile {
  file: File;
  name: string;
}

const Index = () => {
  const [rawFile, setRawFile] = useState<UploadedFile | null>(null);
  const [masterFile, setMasterFile] = useState<UploadedFile | null>(null);
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState("");
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null);
  const [dragOverRaw, setDragOverRaw] = useState(false);
  const [dragOverMaster, setDragOverMaster] = useState(false);
  const rawInputRef = useRef<HTMLInputElement>(null);
  const masterInputRef = useRef<HTMLInputElement>(null);

  const handleFile = (file: File, type: "raw" | "master") => {
    const entry = { file, name: file.name };
    if (type === "raw") setRawFile(entry);
    else setMasterFile(entry);
  };

  const onDrop = useCallback((e: React.DragEvent, type: "raw" | "master") => {
    e.preventDefault();
    if (type === "raw") setDragOverRaw(false);
    else setDragOverMaster(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file, type);
  }, []);

  const handleSubmit = async () => {
    if (!rawFile) {
      setError("Please upload the Raw Details Excel file.");
      return;
    }
    setError("");
    setDownloadUrl(null);
    setProcessing(true);

    const formData = new FormData();
    formData.append("raw_details", rawFile.file);
    if (masterFile) formData.append("promoter_master", masterFile.file);

    const mapping = {
      customer: "Customer Name",
      promoter: "Salesman",
      work_hours: "Work Hours",
      delivered_amt: "Delivered Amt",
      route_coverage: "Route Coverage",
      date: "Date",
    };
    formData.append("column_mapping", JSON.stringify(mapping));

    try {
      const response = await fetch(API_URL, { method: "POST", body: formData });
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`Server error ${response.status}: ${errorText}`);
      }
      const blob = await response.blob();
      setDownloadUrl(URL.createObjectURL(blob));
    } catch (err: any) {
      setError(err.message || "Something went wrong.");
    } finally {
      setProcessing(false);
    }
  };

  const handleDownload = () => {
    if (!downloadUrl) return;
    const a = document.createElement("a");
    a.href = downloadUrl;
    a.download = "salary_calculation.xlsx";
    document.body.appendChild(a);
    a.click();
    a.remove();
  };

  return (
    <div className="min-h-screen bg-background p-4 md:p-8">
      <div className="max-w-4xl mx-auto">
        {/* App Header */}
        <div className="flex items-center gap-3 mb-4">
          <div className="w-10 h-10 rounded-lg bg-header flex items-center justify-center">
            <FileSpreadsheet className="w-5 h-5 text-header-foreground" />
          </div>
          <div>
            <h1 className="text-base font-bold text-foreground leading-tight">Promoter Salary</h1>
            <p className="text-xs text-muted-foreground">Calculation Tool</p>
          </div>
        </div>

        <div className="bg-card rounded-xl shadow-sm border overflow-hidden">
          <div className="h-1 bg-header-accent" />
          <div className="p-6 md:p-8">
            {/* Title Section */}
            <h2 className="text-xl font-bold text-foreground mb-1">Calculate Promoter Salaries</h2>
            <p className="text-sm text-muted-foreground mb-6">
              Upload your Excel sheets with promoter data. The system will process the calculations and provide a downloadable results file.
            </p>

            {/* Two drop zones side by side */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
              <DropZone
                label="Raw Details Excel"
                required
                file={rawFile}
                dragOver={dragOverRaw}
                onDragOver={(e) => { e.preventDefault(); setDragOverRaw(true); }}
                onDragLeave={() => setDragOverRaw(false)}
                onDrop={(e) => onDrop(e, "raw")}
                onClick={() => rawInputRef.current?.click()}
                onRemove={() => setRawFile(null)}
              />
              <input
                ref={rawInputRef}
                type="file"
                accept=".xlsx,.xls"
                className="hidden"
                onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0], "raw")}
              />

              <DropZone
                label="Transport Mapping"
                file={masterFile}
                dragOver={dragOverMaster}
                onDragOver={(e) => { e.preventDefault(); setDragOverMaster(true); }}
                onDragLeave={() => setDragOverMaster(false)}
                onDrop={(e) => onDrop(e, "master")}
                onClick={() => masterInputRef.current?.click()}
                onRemove={() => setMasterFile(null)}
              />
              <input
                ref={masterInputRef}
                type="file"
                accept=".xlsx,.xls,.csv"
                className="hidden"
                onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0], "master")}
              />
            </div>

            {/* Actions row */}
            <div className="flex flex-wrap items-center gap-4">
              <button
                onClick={handleSubmit}
                disabled={processing || !rawFile}
                className="flex items-center gap-2 bg-primary text-primary-foreground px-5 py-2.5 rounded-lg font-semibold text-sm hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {processing ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <Upload className="w-4 h-4" />
                )}
                {processing ? "Processing…" : "Calculate Salaries"}
              </button>

              {downloadUrl && (
                <button
                  onClick={handleDownload}
                  className="flex items-center gap-2 bg-success text-success-foreground px-5 py-2.5 rounded-lg font-semibold text-sm hover:opacity-90 transition-opacity"
                >
                  <Download className="w-4 h-4" />
                  Download Generated SalaryExcel
                </button>
              )}
            </div>

            {error && (
              <p className="mt-3 text-destructive font-medium text-sm">{error}</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

function DropZone({
  label,
  required,
  file,
  dragOver,
  onDragOver,
  onDragLeave,
  onDrop,
  onClick,
  onRemove,
}: {
  label: string;
  required?: boolean;
  file: UploadedFile | null;
  dragOver: boolean;
  onDragOver: (e: React.DragEvent) => void;
  onDragLeave: () => void;
  onDrop: (e: React.DragEvent) => void;
  onClick: () => void;
  onRemove: () => void;
}) {
  if (file) {
    return (
      <div className="border rounded-lg p-4 flex items-center gap-3 bg-accent min-h-[100px]">
        <FileSpreadsheet className="w-5 h-5 text-accent-foreground shrink-0" />
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-foreground truncate">{file.name}</p>
          <p className="text-xs text-muted-foreground">{label}{required ? " *" : ""}</p>
        </div>
        <button onClick={onRemove} className="text-muted-foreground hover:text-destructive transition-colors">
          <X className="w-4 h-4" />
        </button>
      </div>
    );
  }

  return (
    <div
      onDragOver={onDragOver}
      onDragLeave={onDragLeave}
      onDrop={onDrop}
      onClick={onClick}
      className={`border-2 border-dashed rounded-lg p-4 flex items-center justify-center cursor-pointer transition-colors min-h-[100px] ${
        dragOver
          ? "border-upload-hover-border bg-upload-hover-bg"
          : "border-upload-border bg-upload-bg hover:border-upload-hover-border hover:bg-upload-hover-bg"
      }`}
    >
      <div className="text-center">
        <p className="font-medium text-foreground text-sm">
          Drag & drop Excel files
        </p>
        <p className="text-xs text-muted-foreground mt-1">
          {label} · .xlsx, .xls{label === "Transport Mapping" ? ", .csv" : ""} {required && <span className="text-destructive">*</span>}
        </p>
      </div>
    </div>
  );
}

export default Index;
