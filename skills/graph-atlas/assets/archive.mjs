/* Store a small, fixed set of figure companions offline. ZIP APPNOTE §4.3.
   No filenames, directory entries or timestamps come from source data. */
export function figureArchive(svg, companions, png) {
  const encoder = new TextEncoder();
  const files = [["figure.md", companions["figure.md"]], ["figure.svg", svg],
    ["wiki.txt", companions["wiki.txt"]]];
  if (png) files.push(["figure.png", png]);
  if (companions["figure.mmd"]) files.push(["mermaid.md", companions["mermaid.md"]],
    ["figure.mmd", companions["figure.mmd"]]);

  // ZIP stores the CRC of the uncompressed bytes, including the UTF-8 text.
  const table = new Uint32Array(256);
  for (let i = 0; i < table.length; i++) {
    let value = i;
    for (let bit = 0; bit < 8; bit++) value = (value >>> 1) ^ (value & 1 ? 0xedb88320 : 0);
    table[i] = value;
  }
  const records = [], directory = [];
  let offset = 0, length = 0;
  for (const [name, content] of files) {
    const path = encoder.encode(name);
    const bytes = typeof content === "string" ? encoder.encode(content) : content;
    if (!bytes?.length || offset + bytes.length + 30 + path.length >= 0xffffffff) {
      throw new Error("Invalid figure entry");
    }
    let crc = 0xffffffff;
    for (let i = 0; i < bytes.length; i++) crc = (crc >>> 8) ^ table[(crc ^ bytes[i]) & 255];

    const local = new DataView(new ArrayBuffer(30));
    local.setUint32(0, 0x04034b50, true);
    local.setUint16(4, 20, true);
    local.setUint16(6, 0x800, true); // UTF-8, stored without compression
    local.setUint16(12, 33, true); // 1980-01-01, the first DOS calendar day
    local.setUint32(14, ~crc, true);
    local.setUint32(18, bytes.length, true);
    local.setUint32(22, bytes.length, true);
    local.setUint16(26, path.length, true);
    records.push(local, path, bytes);

    const entry = new DataView(new ArrayBuffer(46));
    entry.setUint32(0, 0x02014b50, true);
    entry.setUint16(4, 20, true);
    new Uint8Array(entry.buffer).set(new Uint8Array(local.buffer, 4), 6);
    entry.setUint32(42, offset, true);
    directory.push(entry, path);
    offset += local.byteLength + path.length + bytes.length;
    length += entry.byteLength + path.length;
  }
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true);
  end.setUint16(8, files.length, true);
  end.setUint16(10, files.length, true);
  end.setUint32(12, length, true);
  end.setUint32(16, offset, true);
  return new Blob([...records, ...directory, end], { type: "application/zip" });
}
