"""Open actual native TEST recovery/settings disclosures in browser workflows."""
def open_disclosure(page,selector):
    node=page.locator(selector)
    if node.count() and not node.evaluate('(n)=>n.open'):node.locator(':scope > summary').click()

def reveal_test_recovery(page):
    page.wait_for_function('()=>!missionBusy&&refreshing===0')
    if page.locator('#mission-advanced').count():
        open_disclosure(page,'#mission-actions');open_disclosure(page,'#mission-advanced')
    elif page.locator('#crew-test-recovery').count():
        open_disclosure(page,'#mission-actions');open_disclosure(page,'#crew-test-recovery');open_disclosure(page,'#crew-fleet-tools')
    elif page.locator('#citizen-coordinates').count():open_disclosure(page,'#citizen-coordinates')

def reveal_location_settings(page):
    open_disclosure(page,'#crew-journey-details');open_disclosure(page,'#gps-settings')

def reveal_receipt(page):open_disclosure(page,'#citizen-recovery')
def reveal_role_access(page):
    outer=page.locator('#citizen-access')
    if outer.count() and outer.is_visible():open_disclosure(page,'#citizen-access')
    open_disclosure(page,'#account-switch')

def choose_map_point(page,point):
    """Click real SVG geometry coordinates through its current screen transform."""
    page.locator('#fallback').scroll_into_view_if_needed()
    target=page.evaluate('p=>{const svg=document.getElementById("fallback"),q=svg.createSVGPoint(),xyPoint=xy(p);q.x=xyPoint[0];q.y=xyPoint[1];const screen=q.matrixTransform(svg.getScreenCTM());return {x:screen.x,y:screen.y};}',point)
    page.mouse.click(target['x'],target['y'])

def reveal_facility_editor(page):open_disclosure(page,'#facility-editor')
