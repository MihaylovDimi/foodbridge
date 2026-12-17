Feature: BUG-01 Usernames use Latin letters only
  As FoodBridge
  I want usernames to use only Latin letters, numbers and @/./+/-/_
  So that one organisation cannot pretend to be another with a look-alike name

  # The second row uses a Cyrillic letter. It looks the same as the first
  # row, which is exactly the risk this rule prevents.
  Scenario Outline: Only Latin usernames are accepted
    Given I am on the donor registration page
    When I register with the username "<username>" and the email "<email>"
    Then the registration is <result>

    Examples:
      | username       | email              | result   |
      | NewTest        | latin@test.test    | accepted |
      | NеwTest        | cyrillic@test.test | rejected |
      | Петър          | petar@test.test    | rejected |
      | green.grocer_1 | symbols@test.test  | accepted |
