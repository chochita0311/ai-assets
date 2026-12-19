// Accumulate the decimals supplied by the reader before converting back to
// plotting coordinates. This keeps 0.1 + 0.2 - 0.3 on the zero reference.
export function decimalScale(values) {
  const parts = values.map(v => {
    const [mantissa, exponent = 0] = String(v).split("e");
    const [integer, fraction = ""] = mantissa.split(".");
    return { digits: BigInt(integer + fraction), power: Number(exponent) - fraction.length };
  });
  const power = Math.min(...parts.map(p => p.power));
  return { digits: parts.map(p => p.digits * 10n ** BigInt(p.power - power)),
    number: (digits, shift = 0) => Number(`${digits}e${power + shift}`) };
}
