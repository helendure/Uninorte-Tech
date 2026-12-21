if __name__=='__main__':
    from red_local import main
    main()
else:
    from app import create_app
    app=create_app()
