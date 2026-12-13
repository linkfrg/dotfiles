{
  description = "linkfrg's nix config";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixos-unstable";

    home-manager = {
      url = "github:nix-community/home-manager";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    disko = {
      url = "github:nix-community/disko";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    ignis = {
      url = "github:ignis-sh/ignis/rust-rewrite";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    ignisctl-rs = {
      url = "github:linkfrg/ignisctl-rs";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    firefox-addons = {
      url = "gitlab:rycee/nur-expressions?dir=pkgs/firefox-addons";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    sops-nix = {
      url = "github:Mic92/sops-nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    flake-parts.url = "github:hercules-ci/flake-parts";
    import-tree.url = "github:denful/import-tree";

    spicetify-nix.url = "github:Gerg-L/spicetify-nix";
  };

  outputs = {nixpkgs, ...} @ inputs: let
    systems = ["x86_64-linux" "aarch64-linux"];
    forAllSystems = nixpkgs.lib.genAttrs systems;
  in
    inputs.flake-parts.lib.mkFlake {inherit inputs;} (inputs.import-tree ./modules)
    // {
      devShells = forAllSystems (system: let
        pkgs = import nixpkgs {inherit system;};
        # pkgs = nixpkgs.legacyPackages.${system};
      in {
        default = pkgs.mkShell {
          packages = with pkgs;
            [
              python313Packages.jinja2
              python313Packages.materialyoucolor
              python313Packages.pillow
            ]
            ++ [
              inputs.ignis.packages.${pkgs.system}.ignis
              inputs.ignis.packages.${pkgs.system}.python313Packages.ignis-applications
              inputs.ignis.packages.${pkgs.system}.python313Packages.ignis-notifications
            ];
        };
      });
    };
}
