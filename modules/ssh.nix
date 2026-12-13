{
  flake.homeModules.ssh = {
    programs.ssh = {
      enable = true;
      enableDefaultConfig = false;

      settings = {
        "github.com" = {
          identityFile = "/run/secrets/ssh/github/private";
        };
      };
    };
  };
}
