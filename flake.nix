{
  description = "kixfetch - system metrics collector";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = nixpkgs.legacyPackages.${system};
        pythonPackages = pkgs.python3Packages;
      in
      {
        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            python3
            pythonPackages.pip
            pythonPackages.blessed
            pythonPackages.requests
            pythonPackages.kubernetes
            pythonPackages.prometheus-client
            pythonPackages.influxdb
          ];
        };

        packages.default = pythonPackages.buildPythonApplication {
          pname = "kixfetch";
          version = "0.1.0";
          src = ./.;
          pyproject = true;
          build-system = with pythonPackages; [ setuptools ];
          dependencies = with pythonPackages; [
            blessed
            requests
            kubernetes
            prometheus-client
            influxdb
          ];
        };
      });
}
