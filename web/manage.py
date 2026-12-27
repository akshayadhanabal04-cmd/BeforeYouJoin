import os,sys
if __name__=='__main__':
    if 'collectstatic' in sys.argv:
        os.makedirs("browser_assets",exist_ok=True)
        from assets import export
        export()
    else:
        import cloud
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
