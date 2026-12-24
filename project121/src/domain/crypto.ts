/**
 * Optional password-encrypted backup using the browser's standard Web Crypto
 * API only: PBKDF2-SHA-256 (310,000 iterations) → AES-256-GCM. No custom
 * cryptography. The password is never stored.
 */

const ITERATIONS = 310_000;

function b64(bytes: Uint8Array): string {
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

function unb64(s: string): Uint8Array<ArrayBuffer> {
  const bin = atob(s);
  const out = new Uint8Array(new ArrayBuffer(bin.length));
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

export interface EncryptedEnvelope {
  format: 'p121-encrypted';
  version: 1;
  kdf: 'PBKDF2-SHA256';
  iterations: number;
  salt: string;
  iv: string;
  ciphertext: string;
}

async function deriveKey(password: string, salt: Uint8Array<ArrayBuffer>, iterations: number): Promise<CryptoKey> {
  const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveKey']);
  return crypto.subtle.deriveKey({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations }, base, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
}

export async function encryptText(plain: string, password: string): Promise<EncryptedEnvelope> {
  if (password.length < 8) throw new Error('Use a password of at least 8 characters.');
  const salt = crypto.getRandomValues(new Uint8Array(new ArrayBuffer(16)));
  const iv = crypto.getRandomValues(new Uint8Array(new ArrayBuffer(12)));
  const key = await deriveKey(password, salt, ITERATIONS);
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, new TextEncoder().encode(plain)));
  return { format: 'p121-encrypted', version: 1, kdf: 'PBKDF2-SHA256', iterations: ITERATIONS, salt: b64(salt), iv: b64(iv), ciphertext: b64(ct) };
}

export async function decryptText(env: EncryptedEnvelope, password: string): Promise<string> {
  const key = await deriveKey(password, unb64(env.salt), env.iterations);
  try {
    const pt = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: unb64(env.iv) }, key, unb64(env.ciphertext));
    return new TextDecoder().decode(pt);
  } catch {
    throw new Error('Wrong password or damaged file.');
  }
}

export function isEncryptedEnvelope(x: unknown): x is EncryptedEnvelope {
  return !!x && typeof x === 'object' && (x as EncryptedEnvelope).format === 'p121-encrypted';
}

export { b64 as toBase64, unb64 as fromBase64 };
