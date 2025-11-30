{
  description = "DevShell for WikiScrapper with Playwright support";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
    in
    {
      devShells.${system}.default = pkgs.mkShell {
        # Packages available in the environment
        packages = with pkgs; [
          python3
          python3Packages.pip
          python3Packages.virtualenv
          
          # Playwright system dependencies
          # We need the driver and browsers handled by Nix to avoid
          # patching binaries manually in the venv.
          playwright-driver.browsers 
        ];

        # Environment variables
        # Tell Playwright where to look for browsers installed by Nix
        PLAYWRIGHT_BROWSERS_PATH = "${pkgs.playwright-driver.browsers}";
        PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD = "1";

        # Automation Script
        shellHook = ''
          # Create venv if it doesn't exist
          if [ ! -d "venv" ]; then
            echo "Creating virtual environment..."
            python -m venv venv
          fi

          # Activate venv automatically
          source venv/bin/activate
          
          # Optional: Auto-install project in editable mode if not installed
          # Check if wikiscrapper is installed in pip
          if ! pip show wikiscrapper > /dev/null 2>&1; then
             echo "Installing project in editable mode..."
             pip install -e .
          fi

          echo "🚀 Python DevShell Active | Playwright Browsers Linked"
        '';
      };
    };
}
