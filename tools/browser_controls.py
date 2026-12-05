"""Use the actual native disclosure for manual TEST recovery in browser workflows."""
def reveal_test_recovery(page):
    panel=page.locator('#mission-advanced')
    if panel.count() and panel.is_visible():
        page.wait_for_function('()=>!missionBusy&&refreshing===0')
        if not panel.evaluate('(node)=>node.open'):panel.locator(':scope > summary').click()
