#!/usr/bin/env python3
"""
IPS Patcher - Apply IPS patches to ROM files
A Python utility for applying International Patching System (IPS) patches to ROM files.

Author: Generated for ROM hacking workflow
Version: 1.0.0
"""
import sys
import os
import argparse
from pathlib import Path

__version__ = "1.0.0"

class IPSPatcher:
    """Class for handling IPS patch operations"""
    
    def __init__(self):
        self.verbose = False
    
    def set_verbose(self, verbose=True):
        """Enable/disable verbose output"""
        self.verbose = verbose
    
    def log(self, message):
        """Log message if verbose mode is enabled"""
        if self.verbose:
            print(f"[DEBUG] {message}")
    
    def apply_patch(self, rom_file, patch_file, output_file):
        """
        Apply an IPS patch to a ROM file
        
        Args:
            rom_file (str): Path to the original ROM file
            patch_file (str): Path to the IPS patch file
            output_file (str): Path for the patched output ROM
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.log(f"Reading ROM file: {rom_file}")
            # Read the ROM file
            with open(rom_file, 'rb') as f:
                rom_data = bytearray(f.read())
            
            self.log(f"Original ROM size: {len(rom_data):,} bytes")
            
            self.log(f"Reading IPS patch file: {patch_file}")
            # Read the IPS patch file
            with open(patch_file, 'rb') as f:
                patch_data = f.read()
            
            self.log(f"Patch file size: {len(patch_data):,} bytes")
            
            # Verify IPS header
            if patch_data[:5] != b'PATCH':
                raise ValueError("Invalid IPS patch file - missing PATCH header")
            
            self.log("Valid IPS header found")
            
            # Process patch data
            offset = 5  # Skip "PATCH" header
            patch_count = 0
            
            while offset < len(patch_data):
                # Check for EOF marker
                if patch_data[offset:offset+3] == b'EOF':
                    self.log("Found EOF marker")
                    break
                
                # Read address (3 bytes, big endian)
                if offset + 3 > len(patch_data):
                    break
                address = (patch_data[offset] << 16) | (patch_data[offset+1] << 8) | patch_data[offset+2]
                offset += 3
                
                # Read length (2 bytes, big endian)
                if offset + 2 > len(patch_data):
                    break
                length = (patch_data[offset] << 8) | patch_data[offset+1]
                offset += 2
                
                if length == 0:
                    # RLE encoding
                    if offset + 3 > len(patch_data):
                        break
                    rle_length = (patch_data[offset] << 8) | patch_data[offset+1]
                    rle_byte = patch_data[offset+2]
                    offset += 3
                    
                    self.log(f"RLE patch at 0x{address:06X}: {rle_length} bytes of 0x{rle_byte:02X}")
                    
                    # Extend ROM if necessary
                    if address + rle_length > len(rom_data):
                        old_size = len(rom_data)
                        rom_data.extend(b'\x00' * (address + rle_length - len(rom_data)))
                        self.log(f"Extended ROM from {old_size:,} to {len(rom_data):,} bytes")
                    
                    # Apply RLE patch
                    for i in range(rle_length):
                        rom_data[address + i] = rle_byte
                        
                    patch_count += 1
                else:
                    # Normal patch
                    if offset + length > len(patch_data):
                        break
                    
                    self.log(f"Normal patch at 0x{address:06X}: {length} bytes")
                    
                    # Extend ROM if necessary
                    if address + length > len(rom_data):
                        old_size = len(rom_data)
                        rom_data.extend(b'\x00' * (address + length - len(rom_data)))
                        self.log(f"Extended ROM from {old_size:,} to {len(rom_data):,} bytes")
                    
                    # Apply patch
                    for i in range(length):
                        rom_data[address + i] = patch_data[offset + i]
                    offset += length
                    
                    patch_count += 1
            
            self.log(f"Applied {patch_count} patch segments")
            self.log(f"Final ROM size: {len(rom_data):,} bytes")
            
            # Write the patched ROM
            self.log(f"Writing patched ROM to: {output_file}")
            with open(output_file, 'wb') as f:
                f.write(rom_data)
            
            return True
            
        except Exception as e:
            print(f"Error applying patch: {e}")
            return False

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Apply IPS patches to ROM files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s rom.gba patch.ips patched_rom.gba
  %(prog)s --verbose rom.gba patch.ips patched_rom.gba
  %(prog)s --version
        """
    )
    
    parser.add_argument('rom_file', nargs='?', help='Original ROM file')
    parser.add_argument('patch_file', nargs='?', help='IPS patch file')
    parser.add_argument('output_file', nargs='?', help='Output patched ROM file')
    parser.add_argument('--verbose', '-v', action='store_true', 
                       help='Enable verbose output')
    parser.add_argument('--version', action='version', 
                       version=f'%(prog)s {__version__}')
    
    args = parser.parse_args()
    
    if not all([args.rom_file, args.patch_file, args.output_file]):
        parser.print_help()
        return 1
    
    # Validate input files
    if not os.path.exists(args.rom_file):
        print(f"Error: ROM file '{args.rom_file}' not found")
        return 1
        
    if not os.path.exists(args.patch_file):
        print(f"Error: Patch file '{args.patch_file}' not found")
        return 1
    
    # Create output directory if it doesn't exist
    output_dir = os.path.dirname(args.output_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Apply the patch
    patcher = IPSPatcher()
    patcher.set_verbose(args.verbose)
    
    print(f"Applying IPS patch...")
    print(f"ROM file: {args.rom_file}")
    print(f"Patch file: {args.patch_file}")
    print(f"Output file: {args.output_file}")
    
    if patcher.apply_patch(args.rom_file, args.patch_file, args.output_file):
        print("✅ Successfully applied patch!")
        return 0
    else:
        print("❌ Failed to apply patch!")
        return 1

if __name__ == "__main__":
    sys.exit(main())
