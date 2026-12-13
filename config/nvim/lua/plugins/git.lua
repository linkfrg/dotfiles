vim.pack.add({
  "https://github.com/lewis6991/gitsigns.nvim",
  "https://github.com/sindrets/diffview.nvim",
})

-- gitsigns: hunks, inline old version, blame
require("gitsigns").setup({
  on_attach = function(buf)
    local gs = require("gitsigns")
    local map = function(l, r, d)
      vim.keymap.set("n", l, r, { buffer = buf, desc = d })
    end
    map("]h", function()
      gs.nav_hunk("next")
    end, "Next hunk")
    map("[h", function()
      gs.nav_hunk("prev")
    end, "Prev hunk")
    map("<leader>hp", gs.preview_hunk, "Preview hunk (popup)")
    map("<leader>hi", gs.preview_hunk_inline, "Preview hunk inline (old lines)")
    map("<leader>hd", gs.diffthis, "Diff file vs index")
    map("<leader>hD", function()
      gs.diffthis("~")
    end, "Diff file vs last commit")
    map("<leader>hb", function()
      gs.blame_line({ full = true })
    end, "Blame line")
    map("<leader>hr", gs.reset_hunk, "Reset hunk")
    map("<leader>hs", gs.stage_hunk, "Stage hunk")
  end,
})

-- diffview: side-by-side diffs and file history
vim.keymap.set("n", "<leader>gd", "<cmd>DiffviewOpen<cr>", { desc = "Diff working tree" })
vim.keymap.set("n", "<leader>gh", "<cmd>DiffviewFileHistory %<cr>", { desc = "Current file history" })
vim.keymap.set("n", "<leader>gH", "<cmd>DiffviewFileHistory<cr>", { desc = "Repo history" })
vim.keymap.set("n", "<leader>gq", "<cmd>DiffviewClose<cr>", { desc = "Close diffview" })

-- telescope: git pickers, Enter opens the selected commit in diffview
local actions = require("telescope.actions")
local state = require("telescope.actions.state")

local function open_in_diffview(prompt_bufnr)
  local commit = state.get_selected_entry().value
  actions.close(prompt_bufnr)
  vim.cmd(("DiffviewOpen %s^!"):format(commit))
end

require("telescope").setup({
  pickers = {
    git_commits = { mappings = { i = { ["<CR>"] = open_in_diffview } } },
    git_bcommits = { mappings = { i = { ["<CR>"] = open_in_diffview } } },
  },
})

local tb = require("telescope.builtin")
vim.keymap.set("n", "<leader>gs", tb.git_status, { desc = "Changed files" })
vim.keymap.set("n", "<leader>gc", tb.git_commits, { desc = "Repo commits" })
vim.keymap.set("n", "<leader>gC", tb.git_bcommits, { desc = "Commits touching this file" })
vim.keymap.set("n", "<leader>gb", tb.git_branches, { desc = "Branches" })
