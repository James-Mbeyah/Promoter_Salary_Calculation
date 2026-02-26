import { useState, useRef, useCallback } from "react";
import { Upload, FileSpreadsheet, Download, X, Loader2, MessageCircle } from "lucide-react";

const API_BASE = "http://10.2.42.127:8000";
const API_URL = `${API_BASE}/api/v1/process-salary`;
const WHATSAPP_URL = `${API_BASE}/api/v1/send-whatsapp`;

interface UploadedFile {
  file: File;
  name: string;
}

const Index = () => {
  const [rawFile, setRawFile] = useState<UploadedFile | null>(null);
  const [masterFile, setMasterFile] = useState<UploadedFile | null>(null);
  const [contactFile, setContactFile] = useState<UploadedFile | null>(null);
  const [processing, setProcessing] = useState(false);
  const [sendingWhatsApp, setSendingWhatsApp] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null);
  const [contactsAvailable, setContactsAvailable] = useState(false);
  const [dragOverRaw, setDragOverRaw] = useState(false);
  const [dragOverMaster, setDragOverMaster] = useState(false);
  const [dragOverContact, setDragOverContact] = useState(false);
  const rawInputRef = useRef<HTMLInputElement>(null);
  const masterInputRef = useRef<HTMLInputElement>(null);
  const contactInputRef = useRef<HTMLInputElement>(null);

  const handleFile = (file: File, type: "raw" | "master" | "contact") => {
    const entry = { file, name: file.name };
    if (type === "raw") setRawFile(entry);
    else if (type === "master") setMasterFile(entry);
    else setContactFile(entry);
  };

  const onDrop = useCallback((e: React.DragEvent, type: "raw" | "master" | "contact") => {
    e.preventDefault();
    if (type === "raw") setDragOverRaw(false);
    else if (type === "master") setDragOverMaster(false);
    else setDragOverContact(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file, type);
  }, []);

  const handleSubmit = async () => {
    if (!rawFile) {
      setError("Please upload the Raw Details Excel file.");
      return;
    }
    setError("");
    setStatus("");
    setDownloadUrl(null);
    setContactsAvailable(false);
    setProcessing(true);

    const formData = new FormData();
    formData.append("raw_details", rawFile.file);
    if (masterFile) formData.append("promoter_master", masterFile.file);
    if (contactFile) formData.append("contact_file", contactFile.file);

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
      const data = await response.json();
      setStatus(data.message || "Calculation complete!");
      setDownloadUrl(data.download_url);
      setContactsAvailable(!!data.contacts_available);
    } catch (err: any) {
      setError(err.message || "Something went wrong.");
    } finally {
      setProcessing(false);
    }
  };

  const handleDownload = () => {
    if (!downloadUrl) return;
    window.location.href = `${API_BASE}${downloadUrl}`;
  };

  const handleSendWhatsApp = async () => {
    setSendingWhatsApp(true);
    try {
      const res = await fetch(WHATSAPP_URL, { method: "POST" });
      const data = await res.json();
      if (res.ok) {
        let msg = data.message || "Messages sent!";
        if (data.failed && data.failed.length > 0) {
          msg += `\n\nFailed for: ${data.failed.join(", ")}`;
        }
        alert(msg);
      } else {
        alert("Error: " + (data.detail || "Unknown error"));
      }
    } catch (err: any) {
      alert("Network error: " + err.message);
    } finally {
      setSendingWhatsApp(false);
    }
  };

  return (
    <div className="min-h-screen bg-background p-4 md:p-8">
      <div className="max-w-4xl mx-auto">
        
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
            
            <h2 className="text-xl font-bold text-foreground mb-1">Calculate Promoter Salaries</h2>
            <p className="text-sm text-muted-foreground mb-6">
              Upload your Excel sheets with promoter data. The system will process the calculations and provide a downloadable results file.
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <DropZone
                label="Promoter Performance Excel"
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
                label="Promoter Transport Mapping"
                hint="optional · transport"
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

            <div className="mb-6">
              <DropZone
                label="Contact List"
                hint="optional · for WhatsApp · Name & Phone columns"
                file={contactFile}
                dragOver={dragOverContact}
                onDragOver={(e) => { e.preventDefault(); setDragOverContact(true); }}
                onDragLeave={() => setDragOverContact(false)}
                onDrop={(e) => onDrop(e, "contact")}
                onClick={() => contactInputRef.current?.click()}
                onRemove={() => setContactFile(null)}
              />
              <input
                ref={contactInputRef}
                type="file"
                accept=".xlsx,.xls,.csv"
                className="hidden"
                onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0], "contact")}
              />
            </div>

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
                  Download Excel
                </button>
              )}

              {contactsAvailable && (
                <button
                  onClick={handleSendWhatsApp}
                  disabled={sendingWhatsApp}
                  className="flex items-center gap-2 bg-whatsapp text-whatsapp-foreground px-5 py-2.5 rounded-lg font-semibold text-sm hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {sendingWhatsApp ? (
                    <Loader2 className="w-4 h-4 animate-spin" />
                  ) : (
                    <MessageCircle className="w-4 h-4" />
                  )}
                  {sendingWhatsApp ? "Sending…" : "Send WhatsApp Messages"}
                </button>
              )}
            </div>

            {status && (
              <p className="mt-3 text-success font-medium text-sm">{status}</p>
            )}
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
  hint,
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
  hint?: string;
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
          <p className="text-xs text-muted-foreground">
            {label}{required ? " *" : ""}{hint ? ` · ${hint}` : ""}
          </p>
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
          {label}{required ? <span className="text-destructive"> *</span> : ""}
        </p>
        <p className="text-xs text-muted-foreground mt-1">
          {hint ? hint : "Drag & drop or click to browse"}
        </p>
      </div>
    </div>
  );
}

export default Index;
